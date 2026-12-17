import logging
import re
from datetime import datetime, timedelta, timezone

from flask import Blueprint, g, jsonify, request
from sqlalchemy import func, select
from werkzeug.security import check_password_hash, generate_password_hash

from . import ratelimit
from .auth import login_required, make_token
from .config import PLATFORM_LIMITS, POST_STATUSES, Config
from .errors import ApiError, body, text
from .google_auth import google_profile
from .jobs import release_due_posts
from .models import Brand, Contact, Job, Post, Session, User, utcnow

api = Blueprint("api", __name__, url_prefix="/api")
log = logging.getLogger("api")
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ---------- health ----------
@api.get("/health")
def health():
    checks = {"database": "ok"}
    try:
        Session.execute(select(1))
    except Exception:
        checks["database"] = "down"
    if Config.QUEUE == "celery" and not Config.CELERY_EAGER:
        try:
            ratelimit._redis().ping()
            checks["queue"] = "ok"
        except Exception:
            checks["queue"] = "down"
    else:
        checks["queue"] = "built-in"
    ok = "down" not in checks.values()
    return jsonify({"ok": ok, **checks}), 200 if ok else 503


@api.get("/config")
def public_config():
    return jsonify({"platforms": PLATFORM_LIMITS, "statuses": POST_STATUSES, "siteUrl": Config.SITE_URL,
                    "googleClientId": Config.GOOGLE_CLIENT_ID or None,
                    "storage": "temporary" if Config.TEMP_STORAGE else "database"})


# ---------- auth ----------
@api.post("/auth/signup")
def signup():
    if not ratelimit.allow(f"signup:{request.remote_addr}", 10, 3600):
        raise ApiError(429, "Too many sign-ups from here. Try again later")
    data = body()
    email = text(data, "email", 254, True).lower()
    if not EMAIL.match(email):
        raise ApiError(400, "Enter a valid email address")
    password = str(data.get("password") or "")
    if len(password) < 8:
        raise ApiError(400, "Use at least 8 characters for your password")
    if Session.scalar(select(User).where(User.email == email)):
        raise ApiError(409, "An account with this email already exists. Log in instead")
    user = User(email=email, name=text(data, "name", 100), password_hash=generate_password_hash(password))
    Session.add(user)
    Session.commit()
    log.info("New account", extra={"user_id": user.id})
    return jsonify({"token": make_token(user), "user": user.to_dict()}), 201


@api.post("/auth/login")
def login():
    if not ratelimit.allow(f"login:{request.remote_addr}", 20, 600):
        raise ApiError(429, "Too many attempts. Wait a few minutes and try again")
    data = body()
    user = Session.scalar(select(User).where(User.email == text(data, "email", 254).lower()))
    if user and user.password_hash.startswith("!"):
        raise ApiError(401, "This account signs in with Google. Use the Google button")
    if not user or not check_password_hash(user.password_hash, str(data.get("password") or "")):
        raise ApiError(401, "Email or password is wrong")
    return jsonify({"token": make_token(user), "user": user.to_dict()})


@api.post("/auth/google")
def google_login():
    if not ratelimit.allow(f"google:{request.remote_addr}", 30, 600):
        raise ApiError(429, "Too many attempts. Wait a few minutes and try again")
    p = google_profile(str(body().get("accessToken") or ""))
    user = Session.scalar(select(User).where(User.google_sub == p["sub"]))
    is_new = False
    if user is None:
        user = Session.scalar(select(User).where(User.email == p["email"]))
        if user is not None:
            if not p["verified"]:
                raise ApiError(409, "An account with this email already exists. Log in with your password")
            user.google_sub = p["sub"]                       # link Google to the existing account
        else:
            user = User(email=p["email"], name=p["name"], google_sub=p["sub"],
                        password_hash="!google")             # no password: Google-only account
            Session.add(user)
            is_new = True
    if p["picture"]:
        user.avatar_url = p["picture"]
    if not user.name and p["name"]:
        user.name = p["name"]
    Session.commit()
    log.info("Google sign-in", extra={"user_id": user.id, "status": "new" if is_new else "existing"})
    return jsonify({"token": make_token(user), "user": user.to_dict(), "isNew": is_new}), 201 if is_new else 200


@api.get("/auth/me")
@login_required
def me():
    return jsonify(g.user.to_dict())


# ---------- settings ----------
@api.get("/settings")
@login_required
def get_settings():
    key = g.user.gemini_key or ""
    return jsonify({"name": g.user.name, "email": g.user.email,
                    "geminiKey": f"••••{key[-4:]}" if key else "", "serverKey": Config.SERVER_AI_KEY})


@api.put("/settings")
@login_required
def put_settings():
    data = body()
    if "name" in data:
        g.user.name = text(data, "name", 100)
    if "geminiKey" in data:
        key = str(data.get("geminiKey") or "").strip()
        if key and not re.fullmatch(r"[A-Za-z0-9_\-]{20,200}", key):
            raise ApiError(400, "That does not look like a Gemini API key. Copy it again from Google AI Studio")
        g.user.gemini_key = key or None
    Session.commit()
    return jsonify(g.user.to_dict())


# ---------- website contact form ----------
@api.post("/contact")
def contact():
    if not ratelimit.allow(f"contact:{request.remote_addr}", 5, 600):
        raise ApiError(429, "Too many messages from here. Please email us instead")
    data = body()
    email = text(data, "email", 254, True, "Email")
    if not EMAIL.match(email):
        raise ApiError(400, "Enter a valid email address")
    Session.add(Contact(name=text(data, "name", 100, True, "Name"), email=email,
                        topic=text(data, "topic", 100), message=text(data, "message", 5000, True, "Message")))
    Session.commit()
    log.info("Website contact message received")
    return jsonify({"ok": True}), 201


# ---------- helpers ----------
def owned(model, item_id):
    item = Session.get(model, item_id)
    if item is None or item.user_id != g.user.id:
        raise ApiError(404, "Not found")
    return item


def own_brand_id(brand_id):
    if not brand_id:
        return None
    brand = Session.get(Brand, brand_id)
    return brand.id if brand and brand.user_id == g.user.id else None


def platforms_from(value):
    items = value if isinstance(value, list) else []
    return [p for p in dict.fromkeys(items) if p in PLATFORM_LIMITS]


def parse_when(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        raise ApiError(400, "That date and time is not valid")
    if dt.tzinfo:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


# ---------- brands ----------
@api.get("/brands")
@login_required
def list_brands():
    rows = Session.scalars(select(Brand).where(Brand.user_id == g.user.id).order_by(Brand.created_at))
    return jsonify([b.to_dict() for b in rows])


def apply_brand(brand, data):
    for f in Brand.FIELDS:
        if f in data:
            setattr(brand, f, text(data, f, 300, required=(f == "name")))


@api.post("/brands")
@login_required
def create_brand():
    data = body()
    text(data, "name", 120, True)
    brand = Brand(user_id=g.user.id)
    apply_brand(brand, data)
    Session.add(brand)
    Session.commit()
    return jsonify(brand.to_dict()), 201


@api.put("/brands/<brand_id>")
@login_required
def update_brand(brand_id):
    brand = owned(Brand, brand_id)
    apply_brand(brand, body())
    Session.commit()
    return jsonify(brand.to_dict())


@api.delete("/brands/<brand_id>")
@login_required
def delete_brand(brand_id):
    brand = owned(Brand, brand_id)
    for p in Session.scalars(select(Post).where(Post.brand_id == brand.id)):
        p.brand_id = None
    Session.delete(brand)
    Session.commit()
    return jsonify({"ok": True})


# ---------- posts ----------
def apply_post(post, data):
    if "text" in data:
        post.text = str(data.get("text") or "")[:70000]
    if "platforms" in data:
        post.platforms = platforms_from(data["platforms"])
    if "brandId" in data:
        post.brand_id = own_brand_id(data["brandId"])
    if "scheduledAt" in data:
        post.scheduled_at = parse_when(data["scheduledAt"])
    if "imageIdea" in data:
        post.image_idea = text(data, "imageIdea", 500)
    if "score" in data:
        try:
            post.score = None if data["score"] is None else max(0, min(100, round(float(data["score"]))))
        except (TypeError, ValueError):
            post.score = None
    if "status" in data:
        if data["status"] not in POST_STATUSES:
            raise ApiError(400, "Unknown status")
        post.status = data["status"]
    if not post.text.strip():
        raise ApiError(400, "Write something first")
    if post.status == "scheduled" and not post.scheduled_at:
        raise ApiError(400, "Pick a date and time to schedule")
    too_long = [p for p in post.platforms or [] if len(post.text) > PLATFORM_LIMITS[p]]
    if too_long:
        raise ApiError(400, f"The caption is too long for {', '.join(too_long)}")
    if post.status == "published":
        post.published_at = post.published_at or utcnow()
    else:
        post.published_at = None


@api.get("/posts")
@login_required
def list_posts():
    release_due_posts(g.user.id)
    q = select(Post).where(Post.user_id == g.user.id)
    status = request.args.get("status")
    if status in POST_STATUSES:
        q = q.where(Post.status == status)
    rows = Session.scalars(q.order_by(Post.scheduled_at.is_(None), Post.scheduled_at, Post.created_at.desc()))
    return jsonify([p.to_dict() for p in rows])


@api.post("/posts")
@login_required
def create_post():
    post = Post(user_id=g.user.id, platforms=[], status="draft")
    apply_post(post, body())
    Session.add(post)
    Session.commit()
    return jsonify(post.to_dict()), 201


@api.put("/posts/<post_id>")
@login_required
def update_post(post_id):
    post = owned(Post, post_id)
    try:
        apply_post(post, body())
    except ApiError:
        Session.rollback()  # a rejected edit changes nothing
        raise
    Session.commit()
    return jsonify(post.to_dict())


@api.delete("/posts/<post_id>")
@login_required
def delete_post(post_id):
    Session.delete(owned(Post, post_id))
    Session.commit()
    return jsonify({"ok": True})


@api.get("/stats")
@login_required
def stats():
    release_due_posts(g.user.id)
    counts = dict(Session.execute(
        select(Post.status, func.count()).where(Post.user_id == g.user.id).group_by(Post.status)).all())
    avg = Session.scalar(select(func.avg(Post.score)).where(Post.user_id == g.user.id, Post.score.is_not(None)))
    week = Session.scalar(select(func.count()).select_from(Post).where(
        Post.user_id == g.user.id, Post.status.in_(("scheduled", "draft")),
        Post.scheduled_at >= utcnow(), Post.scheduled_at < utcnow() + timedelta(days=7)))
    return jsonify({
        "total": sum(counts.values()), **{s: counts.get(s, 0) for s in POST_STATUSES},
        "avgScore": round(avg) if avg is not None else None, "nextSevenDays": week,
    })


# ---------- AI jobs (async) ----------
def _brand_context(brand_id):
    bid = own_brand_id(brand_id)
    return (bid, Session.get(Brand, bid).context()) if bid else (None, None)


def job_input(kind, data):
    platform = data.get("platform") if data.get("platform") in PLATFORM_LIMITS else "Instagram"
    brand_id, brand = _brand_context(data.get("brandId"))
    if kind == "captions":
        return {"topic": text(data, "topic", 500, True, "Topic"), "platform": platform,
                "limit": PLATFORM_LIMITS[platform], "tone": text(data, "tone", 50),
                "language": text(data, "language", 30), "brand": brand}
    if kind in ("hashtags", "score"):
        return {"text": text(data, "text", 5000, True, "Post text"), "platform": platform, "brand": brand}
    if kind == "plan":
        if not brand:
            raise ApiError(400, "Pick a brand first (add one under Brands)")
        platforms = platforms_from(data.get("platforms")) or ["Instagram"]
        start = str(data.get("startDate") or "")
        try:
            datetime.strptime(start, "%Y-%m-%d")
        except ValueError:
            start = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        try:
            tz = max(-840, min(840, int(data.get("tzOffset", 0))))
        except (TypeError, ValueError):
            tz = 0
        return {"brand": brand, "brandId": brand_id, "platforms": platforms,
                "limit": min(PLATFORM_LIMITS[p] for p in platforms),
                "weeks": max(1, min(4, int(data.get("weeks") or 2))),
                "perWeek": max(1, min(7, int(data.get("perWeek") or 3))),
                "goal": text(data, "goal", 300), "startDate": start, "tzOffset": tz}
    raise ApiError(404, "Unknown AI tool")


@api.post("/ai/<kind>")
@login_required
def start_ai_job(kind):
    inp = job_input(kind, body())
    if not ratelimit.allow(f"ai:{g.user.id}", Config.AI_JOBS_PER_MINUTE):
        raise ApiError(429, "That's a lot of AI requests. Wait a minute and try again")
    inp["requestId"] = g.request_id
    job = Job(user_id=g.user.id, kind=kind, input=inp)
    Session.add(job)
    Session.commit()
    try:
        if Config.CELERY_EAGER or Config.QUEUE == "celery":
            from .tasks import run_ai_job
            run_ai_job.delay(job.id)
        elif Config.QUEUE == "inline":
            from .jobs import run_inline
            run_inline(job.id)
        else:
            from . import localqueue
            localqueue.submit(job.id)
    except Exception as e:  # broker down: say so instead of leaving the job queued forever
        log.error("Could not queue AI job: %s", e, extra={"job_id": job.id})
        job.status, job.error = "failed", "The task queue is offline. Please try again in a minute."
        Session.commit()
        raise ApiError(503, job.error)
    Session.refresh(job)  # in eager mode the task has already run
    log.info("AI job queued", extra={"job_id": job.id, "kind": kind, "user_id": g.user.id})
    return jsonify(job.to_dict()), 202


@api.get("/jobs/<job_id>")
@login_required
def get_job(job_id):
    return jsonify(owned(Job, job_id).to_dict())


@api.get("/jobs")
@login_required
def list_jobs():
    rows = Session.scalars(select(Job).where(Job.user_id == g.user.id).order_by(Job.created_at.desc()).limit(20))
    return jsonify([j.to_dict() for j in rows])
