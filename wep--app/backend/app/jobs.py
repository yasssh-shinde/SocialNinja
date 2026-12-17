"""The work behind every background job. Run either by Celery (tasks.py) or by the built-in queue (localqueue.py)."""
import logging
from datetime import datetime, timedelta

from . import ai_client
from .config import PLATFORM_LIMITS
from .models import Job, Post, SessionFactory, User, utcnow

log = logging.getLogger("worker.jobs")
MAX_RETRIES = 3
RETRY = "retry"


def retry_delay(attempt):
    return 5 * 2 ** attempt  # 5s, 10s, 20s


def _clip(text, limit):
    return "".join(list(str(text or ""))[:limit]).strip()


def _plan_posts(session, job, result):
    """Turn the AI plan into draft posts on the calendar."""
    inp = job.input
    platforms = inp["platforms"]
    limit = min(PLATFORM_LIMITS[p] for p in platforms)
    days = inp["weeks"] * 7
    start = datetime.strptime(inp["startDate"], "%Y-%m-%d")
    offset = timedelta(minutes=int(inp.get("tzOffset", 0)))  # browser's getTimezoneOffset()
    created = []
    for item in (result.get("posts") or [])[: inp["weeks"] * inp["perWeek"]]:
        text = _clip(item.get("caption"), limit)
        if not text:
            continue
        try:
            day = max(0, min(days - 1, int(item.get("day", 0))))
        except (TypeError, ValueError):
            day = 0
        try:
            hh, mm = (int(x) for x in str(item.get("time", "10:00")).split(":")[:2])
            if not (0 <= hh < 24 and 0 <= mm < 60):
                raise ValueError
        except (TypeError, ValueError):
            hh, mm = 10, 0
        local = start + timedelta(days=day, hours=hh, minutes=mm)
        post = Post(user_id=job.user_id, brand_id=inp.get("brandId"), text=text, platforms=platforms,
                    status="draft", scheduled_at=local + offset, image_idea=_clip(item.get("imageIdea"), 500))
        session.add(post)
        created.append(post)
    if not created:
        raise ai_client.AIError("The AI did not return a usable plan. Please try again.")
    session.flush()
    return {"created": [p.to_dict() for p in created]}


def _clean(kind, result):
    """Keep only the fields the app shows, in the shapes it expects."""
    if kind == "captions":
        caps = [str(c).strip() for c in (result.get("captions") or []) if str(c).strip()][:3]
        if not caps:
            raise ai_client.AIError("The AI did not return any captions. Please try again.")
        return {"captions": caps}
    if kind == "hashtags":
        tags = []
        for t in result.get("hashtags") or []:
            t = "#" + str(t).lstrip("#").replace(" ", "")
            if len(t) > 1 and t not in tags:
                tags.append(t)
        return {"hashtags": tags[:15]}
    if kind == "score":
        try:
            score = max(0, min(100, round(float(result.get("score")))))
        except (TypeError, ValueError):
            score = 50
        lst = lambda k: [str(x) for x in (result.get(k) or [])][:3]  # noqa: E731
        return {"score": score, "verdict": str(result.get("verdict", ""))[:300], "working": lst("working"),
                "improve": lst("improve"), "bestTime": str(result.get("bestTime", ""))[:120]}
    return result


def process_job(job_id, final_attempt=True):
    """Run one AI job. Returns RETRY when the AI was unavailable and another attempt should follow."""
    with SessionFactory() as s:
        job = s.get(Job, job_id)
        if job is None or job.status in ("done", "failed"):
            return None
        job.status, job.attempts = "running", job.attempts + 1
        s.commit()
        extra = {"job_id": job.id, "user_id": job.user_id, "kind": job.kind}
        log.info("AI job started", extra=extra)
        try:
            user = s.get(User, job.user_id)
            payload = {k: v for k, v in job.input.items() if k not in ("brandId", "tzOffset", "startDate", "requestId")}
            raw = ai_client.call(job.kind, payload, request_id=job.input.get("requestId"),
                                 api_key=user.gemini_key if user else None)
            job.result = _plan_posts(s, job, raw) if job.kind == "plan" else _clean(job.kind, raw)
            job.status, job.error = "done", None
            log.info("AI job done", extra=extra)
        except ai_client.AIUnavailable as e:
            if not final_attempt:
                job.status, job.error = "queued", f"Retrying: {e}"
                s.commit()
                log.warning("AI job will retry: %s", e, extra=extra)
                return RETRY
            job.status, job.error = "failed", str(e)[:500]
            log.error("AI job failed after retries: %s", e, extra=extra)
        except ai_client.AIError as e:
            job.status, job.error = "failed", str(e)[:500]
            log.warning("AI job refused: %s", e, extra=extra)
        except Exception:
            s.rollback()
            job = s.get(Job, job_id)
            job.status, job.error = "failed", "Something went wrong on our side. Please try again."
            log.exception("AI job crashed", extra=extra)
        s.commit()
    return None


def run_inline(job_id):
    """Serverless hosts (Vercel) stop work when the response is sent, so the job runs inside the request.
    One quick retry only, to stay within the host's time limit."""
    if process_job(job_id, final_attempt=False) == RETRY:
        import time
        time.sleep(2)
        process_job(job_id, final_attempt=True)


def release_due_posts(user_id=None):
    """Scheduled posts whose time has come move to 'ready' so the user can publish them."""
    with SessionFactory() as s:
        q = s.query(Post).filter(Post.status == "scheduled", Post.scheduled_at <= utcnow())
        due = (q.filter(Post.user_id == user_id) if user_id else q).all()
        for p in due:
            p.status = "ready"
        s.commit()
    if due:
        log.info("Released %d due posts", len(due))
    return len(due)


def clean_old_jobs(days=14):
    with SessionFactory() as s:
        n = s.query(Job).filter(Job.created_at < utcnow() - timedelta(days=days)).delete()
        s.commit()
    return n
