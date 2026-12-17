"""SocialNinja AI service: a small internal REST API in front of Gemini.

Only the backend's Celery workers call it. Each endpoint takes JSON and returns JSON;
errors come back as {"error": "...", "retryable": bool} so the worker knows whether to retry.
"""
import hmac
import logging
import os
import time
import uuid

from flask import Flask, g, jsonify, request

import gemini
from logging_setup import setup_logging

log = setup_logging("ai-service")
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 256 * 1024
TOKEN = os.environ.get("AI_SERVICE_TOKEN", "")
if not TOKEN and os.environ.get("APP_ENV") == "production":
    raise RuntimeError("AI_SERVICE_TOKEN must be set in production")


class BadInput(Exception):
    pass


def s(data, key, limit=300):
    return str(data.get(key) or "").strip()[:limit]


def brand_line(brand):
    if not isinstance(brand, dict) or not brand.get("name"):
        return "No brand details were given; write for a friendly small business."
    parts = [f"Brand: {s(brand, 'name', 120)}"]
    for key, label in (("industry", "Industry"), ("audience", "Audience"), ("tone", "Tone of voice"), ("location", "Location")):
        if s(brand, key):
            parts.append(f"{label}: {s(brand, key)}")
    return ". ".join(parts) + "."


def captions(d):
    topic = s(d, "topic", 500)
    if not topic:
        raise BadInput("topic is required")
    platform, limit = s(d, "platform", 20) or "Instagram", int(d.get("limit") or 2200)
    system = (f"You are SocialNinja, an expert social media copywriter. {brand_line(d.get('brand'))} "
              f"Write for {platform}; each caption must be under {limit} characters including hashtags. "
              "Open with a strong first-line hook, use plain human language and end with a clear call to action. "
              "Never invent facts, prices or promises.")
    prompt = (f"Write 3 clearly different caption options about: {topic}. "
              f"Tone: {s(d, 'tone', 50) or 'the brand default'}. "
              + (f"Language: {s(d, 'language', 30)}. " if s(d, "language") else "")
              + 'Put fitting hashtags at the end of each. Return JSON: {"captions": ["...", "...", "..."]}')
    out = gemini.generate_json(system, prompt, 0.9, 4096)
    out["captions"] = [str(c)[:limit] for c in out.get("captions") or []]
    return out


def hashtags(d):
    text = s(d, "text", 3000)
    if not text:
        raise BadInput("text is required")
    system = (f"You pick hashtags for social media posts. {brand_line(d.get('brand'))} "
              "Mix 3 broad, 5 niche and 2 local tags when a location is known. No banned or spammy tags.")
    prompt = f'Post for {s(d, "platform", 20) or "Instagram"}: """{text}"""\nReturn JSON: {{"hashtags": ["#tag", ...]}} with 10 tags.'
    return gemini.generate_json(system, prompt, 0.5, 1024)


def score(d):
    text = s(d, "text", 5000)
    if not text:
        raise BadInput("text is required")
    platform = s(d, "platform", 20) or "Instagram"
    system = (f"You are a strict social media performance analyst. {brand_line(d.get('brand'))} "
              f"Judge the hook, clarity, value, emotion, call to action and fit for {platform}. Be honest; most posts score 40-75.")
    prompt = (f'Post: """{text}"""\nReturn JSON: {{"score": 0-100, "verdict": "one short sentence", '
              '"working": ["up to 3 short points"], "improve": ["up to 3 short, concrete fixes"], '
              f'"bestTime": "best day and time to post this on {platform}"}}')
    return gemini.generate_json(system, prompt, 0.3, 2048)


def plan(d):
    weeks = max(1, min(4, int(d.get("weeks") or 2)))
    per_week = max(1, min(7, int(d.get("perWeek") or 3)))
    platforms = [str(p) for p in (d.get("platforms") or ["Instagram"])][:6]
    limit = int(d.get("limit") or 2200)
    system = (f"You are a social media strategist. {brand_line(d.get('brand'))} "
              "Plan a varied content mix: tips, behind the scenes, customer stories, offers, questions, local and seasonal moments. "
              f"Captions are ready to post, include hashtags and stay under {limit} characters.")
    prompt = (f"Create {weeks * per_week} posts over {weeks} week(s) for {', '.join(platforms)}. "
              + (f"Goal: {s(d, 'goal', 300)}. " if s(d, "goal") else "")
              + f'Return JSON: {{"posts": [{{"day": 0-{weeks * 7 - 1} (days from the start), "time": "HH:MM", '
              '"caption": "...", "imageIdea": "one line describing the photo or video"}]}')
    return gemini.generate_json(system, prompt, 0.8, 8192, timeout=120)


TOOLS = {"captions": captions, "hashtags": hashtags, "score": score, "plan": plan}


@app.before_request
def _auth():
    g.t0 = time.perf_counter()
    g.rid = request.headers.get("X-Request-ID") or uuid.uuid4().hex
    if request.path.startswith("/v1/") and TOKEN:
        given = request.headers.get("X-Service-Token", "")
        if not hmac.compare_digest(given, TOKEN):
            return jsonify({"error": "Not allowed", "retryable": False}), 401


@app.get("/health")
def health():
    return jsonify({"ok": True, "model": gemini.MODEL, "configured": bool(os.environ.get("GEMINI_API_KEY"))})


@app.post("/v1/<tool>")
def run(tool):
    fn = TOOLS.get(tool)
    if fn is None:
        return jsonify({"error": "Unknown tool", "retryable": False}), 404
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Send a JSON object", "retryable": False}), 400
    extra = {"request_id": g.rid, "kind": tool}
    user_key = request.headers.get("X-Gemini-Key", "").strip()
    token = gemini.KEY.set(user_key) if user_key else None
    try:
        out = fn(data)
    except BadInput as e:
        return jsonify({"error": str(e), "retryable": False}), 400
    except (TypeError, ValueError) as e:
        return jsonify({"error": f"Bad input: {e}", "retryable": False}), 400
    except gemini.GeminiError as e:
        log.warning("Gemini error: %s", e.message, extra={**extra, "status": e.status})
        return jsonify({"error": e.message, "retryable": e.retryable}), e.status
    finally:
        if token is not None:
            gemini.KEY.reset(token)
    ms = round((time.perf_counter() - g.t0) * 1000)
    log.info("AI %s done", tool, extra={**extra, "ms": ms})
    return jsonify(out)


@app.errorhandler(Exception)
def _crash(e):
    logging.getLogger("ai-service").exception("Unhandled error", extra={"request_id": g.get("rid")})
    return jsonify({"error": "The AI service hit an error.", "retryable": True}), 500


if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", 5001)), debug=True)
