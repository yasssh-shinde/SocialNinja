from datetime import timedelta

import pytest
import requests

from app import ai_client, jobs, tasks
from app.models import Contact, Job, Post, SessionFactory, User, utcnow


def test_health_and_config(client):
    assert client.get("/api/health").json["ok"] is True
    assert client.get("/api/config").json["platforms"]["X"] == 280


def test_signup_login_me(client):
    r = client.post("/api/auth/signup", json={"email": "Pushpa@Example.com", "password": "longenough1", "name": "Pushpa"})
    assert r.status_code == 201
    assert client.post("/api/auth/signup", json={"email": "pushpa@example.com", "password": "longenough1"}).status_code == 409
    assert client.post("/api/auth/login", json={"email": "pushpa@example.com", "password": "nope"}).status_code == 401
    token = client.post("/api/auth/login", json={"email": "pushpa@example.com", "password": "longenough1"}).json["token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.json["email"] == "pushpa@example.com"
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer junk"}).status_code == 401


def test_signup_validation(client):
    assert client.post("/api/auth/signup", json={"email": "bad", "password": "longenough1"}).status_code == 400
    assert client.post("/api/auth/signup", json={"email": "a@b.co", "password": "short"}).status_code == 400
    assert client.post("/api/auth/signup", data="not json").status_code == 400


def test_brands_are_private(client, auth):
    b = client.post("/api/brands", json={"name": "Chai Corner", "tone": "warm"}, headers=auth).json
    assert client.get("/api/brands", headers=auth).json[0]["name"] == "Chai Corner"
    other = client.post("/api/auth/signup", json={"email": "other@example.com", "password": "longenough1"}).json["token"]
    oh = {"Authorization": f"Bearer {other}"}
    assert client.put(f"/api/brands/{b['id']}", json={"name": "Hacked"}, headers=oh).status_code == 404
    assert client.put(f"/api/brands/{b['id']}", json={"name": ""}, headers=auth).status_code == 400
    assert client.delete(f"/api/brands/{b['id']}", headers=auth).json["ok"] is True


def test_posts_validation_and_status(client, auth):
    assert client.post("/api/posts", json={"text": "x" * 281, "platforms": ["X"]}, headers=auth).status_code == 400
    assert client.post("/api/posts", json={"text": "Hi", "status": "scheduled"}, headers=auth).status_code == 400
    p = client.post("/api/posts", json={"text": "Hello", "platforms": ["X", "Nope"]}, headers=auth).json
    assert p["platforms"] == ["X"] and p["status"] == "draft"
    # a rejected edit changes nothing
    assert client.put(f"/api/posts/{p['id']}", json={"text": "y" * 300}, headers=auth).status_code == 400
    assert client.get("/api/posts", headers=auth).json[0]["text"] == "Hello"
    pub = client.put(f"/api/posts/{p['id']}", json={"status": "published"}, headers=auth).json
    assert pub["publishedAt"]
    stats = client.get("/api/stats", headers=auth).json
    assert stats["published"] == 1 and stats["total"] == 1
    assert client.delete(f"/api/posts/{p['id']}", headers=auth).status_code == 200


def fake_ai(monkeypatch, fn):
    calls = []

    def call(kind, payload, request_id=None, api_key=None):
        calls.append((kind, payload, request_id))
        return fn(kind, payload)

    monkeypatch.setattr(jobs.ai_client, "call", call)
    return calls


def test_caption_job(client, auth, monkeypatch):
    calls = fake_ai(monkeypatch, lambda k, p: {"captions": ["One", " ", "Two", "Three", "Four"]})
    r = client.post("/api/ai/captions", json={"topic": "Monsoon chai offer", "platform": "X"}, headers=auth)
    assert r.status_code == 202
    job = client.get(f"/api/jobs/{r.json['id']}", headers=auth).json
    assert job["status"] == "done" and job["result"]["captions"] == ["One", "Two", "Three"]
    kind, payload, rid = calls[0]
    assert kind == "captions" and payload["limit"] == 280 and "requestId" not in payload and rid


def test_job_errors(client, auth, monkeypatch):
    def refuse(k, p):
        raise ai_client.AIError("Gemini refused")
    fake_ai(monkeypatch, refuse)
    job = client.post("/api/ai/hashtags", json={"text": "Fresh bread"}, headers=auth).json
    assert job["status"] == "failed" and job["error"] == "Gemini refused"

    def down(k, p):
        raise ai_client.AIUnavailable("quota")
    fake_ai(monkeypatch, down)
    assert client.post("/api/ai/score", json={"text": "Fresh bread"}, headers=auth).json["status"] == "failed"
    assert client.post("/api/ai/captions", json={}, headers=auth).status_code == 400
    assert client.post("/api/ai/nope", json={"topic": "x"}, headers=auth).status_code == 404


def test_score_is_clamped(client, auth, monkeypatch):
    fake_ai(monkeypatch, lambda k, p: {"score": 140, "verdict": "Great", "working": ["a", "b", "c", "d"]})
    res = client.post("/api/ai/score", json={"text": "Hi"}, headers=auth).json["result"]
    assert res["score"] == 100 and len(res["working"]) == 3 and res["improve"] == []


def test_plan_job_creates_drafts(client, auth, monkeypatch):
    brand = client.post("/api/brands", json={"name": "Bake House"}, headers=auth).json
    assert client.post("/api/ai/plan", json={"weeks": 1}, headers=auth).status_code == 400  # needs a brand
    fake_ai(monkeypatch, lambda k, p: {"posts": [
        {"day": 0, "time": "09:30", "caption": "Morning bake", "imageIdea": "Bread"},
        {"day": 99, "time": "bad", "caption": "Late"},
        {"day": 1, "time": "18:00", "caption": ""},
    ]})
    job = client.post("/api/ai/plan", json={"brandId": brand["id"], "weeks": 1, "perWeek": 3, "platforms": ["X"],
                                            "startDate": "2027-01-04", "tzOffset": -330}, headers=auth).json
    assert job["status"] == "done"
    created = job["result"]["created"]
    assert [p["text"] for p in created] == ["Morning bake", "Late"]
    assert created[0]["scheduledAt"] == "2027-01-04T04:00:00Z"   # 09:30 in India = 04:00 UTC
    assert created[1]["scheduledAt"] == "2027-01-10T04:30:00Z"   # day clamped to 6, time fell back to 10:00
    assert all(p["brandId"] == brand["id"] for p in created)


def test_release_due_posts(client, auth):
    p = client.post("/api/posts", json={"text": "Due", "status": "scheduled",
                                        "scheduledAt": (utcnow() - timedelta(minutes=1)).isoformat() + "Z"}, headers=auth).json
    assert tasks.release_due_posts() >= 1
    with SessionFactory() as s:
        assert s.get(Post, p["id"]).status == "ready"


class FakeResp:
    def __init__(self, status, body):
        self.status_code, self._body, self.ok = status, body, status < 400

    def json(self):
        return self._body


@pytest.mark.parametrize("status,body,exc", [
    (429, {"error": "quota"}, ai_client.AIUnavailable),
    (400, {"error": "bad"}, ai_client.AIError),
    (501, {"error": "no key", "retryable": False}, ai_client.AIError),
    (500, {"error": "flaky", "retryable": True}, ai_client.AIUnavailable),
])
def test_ai_client_errors(monkeypatch, status, body, exc):
    monkeypatch.setattr(ai_client.requests, "post", lambda *a, **k: FakeResp(status, body))
    with pytest.raises(exc):
        ai_client.call("captions", {})


def test_ai_client_unreachable(monkeypatch):
    def boom(*a, **k):
        raise requests.ConnectionError("down")
    monkeypatch.setattr(ai_client.requests, "post", boom)
    with pytest.raises(ai_client.AIUnavailable):
        ai_client.call("captions", {})


def test_website_and_app_routes(client):
    home = client.get("/")
    assert home.status_code == 200 and b"<html" in home.data.lower()
    assert client.get("/pricing").status_code == 200            # pretty URL -> pricing.html
    assert client.get("/js/site.js").status_code == 200
    assert client.get("/no-such-page").status_code == 404
    assert client.get("/../secret.key").status_code == 404
    assert client.get("/app").status_code == 301
    assert client.get("/app/").status_code == 503                # the test run has no built UI
    assert client.get("/api/nothing").status_code == 404


def test_settings_key(client, auth):
    me = client.get("/api/auth/me", headers=auth).json
    assert me["hasAiKey"] is False
    assert client.put("/api/settings", json={"geminiKey": "bad key!"}, headers=auth).status_code == 400
    me = client.put("/api/settings", json={"geminiKey": "AIzaSyA-test_key_1234567890abcd", "name": "P"}, headers=auth).json
    assert me["hasAiKey"] and me["aiReady"] and me["name"] == "P"
    shown = client.get("/api/settings", headers=auth).json["geminiKey"]
    assert shown == "••••abcd"                                     # the key itself is never sent back
    assert client.put("/api/settings", json={"geminiKey": ""}, headers=auth).json["hasAiKey"] is False


def test_user_key_is_passed_to_ai(client, auth, monkeypatch):
    client.put("/api/settings", json={"geminiKey": "AIzaSyA-test_key_1234567890wxyz"}, headers=auth)
    seen = {}

    def call(kind, payload, request_id=None, api_key=None):
        seen["key"] = api_key
        return {"hashtags": ["#a"]}
    monkeypatch.setattr(jobs.ai_client, "call", call)
    client.post("/api/ai/hashtags", json={"text": "Hi"}, headers=auth)
    assert seen["key"] == "AIzaSyA-test_key_1234567890wxyz"


def test_contact_form(client):
    assert client.post("/api/contact", json={"name": "A", "email": "nope", "message": "Hi"}).status_code == 400
    assert client.post("/api/contact", json={"name": "A", "email": "a@b.co", "message": ""}).status_code == 400
    assert client.post("/api/contact", json={"name": "Asha", "email": "a@b.co", "topic": "Sales", "message": "Hello"}).status_code == 201
    with SessionFactory() as s:
        assert s.query(Contact).filter_by(email="a@b.co").one().topic == "Sales"


def test_local_queue_retries_then_succeeds(client, auth, monkeypatch):
    from app import localqueue
    calls = []

    def flaky(kind, payload, request_id=None, api_key=None):
        calls.append(1)
        if len(calls) == 1:
            raise ai_client.AIUnavailable("quota")
        return {"captions": ["Works"]}
    monkeypatch.setattr(jobs.ai_client, "call", flaky)
    monkeypatch.setattr(jobs, "retry_delay", lambda attempt: 0)
    monkeypatch.setattr(localqueue.time, "sleep", lambda s: None)
    with SessionFactory() as s:
        user = s.query(User).order_by(User.created_at.desc()).first()
        job = Job(user_id=user.id, kind="captions", input={"topic": "x", "platform": "X", "limit": 280})
        s.add(job)
        s.commit()
        jid = job.id
    localqueue._run(jid)
    with SessionFactory() as s:
        job = s.get(Job, jid)
        assert job.status == "done" and job.attempts == 2 and job.result["captions"] == ["Works"]


def test_in_process_ai_service(monkeypatch):
    """Without AI_SERVICE_URL the ai-service code runs inside the API process."""
    from app.config import Config
    monkeypatch.setattr(Config, "AI_SERVICE_URL", "")
    svc = ai_client._local_service()

    class R:
        status_code, ok = 200, True
        def json(self):
            return {"candidates": [{"content": {"parts": [{"text": '{"hashtags": ["#x"]}'}]}}]}
    sent = {}
    monkeypatch.setattr(svc.gemini.requests, "post", lambda url, json, headers, timeout: sent.update(h=headers) or R())
    assert ai_client.call("hashtags", {"text": "Hi"}, api_key="user-key-123")["hashtags"] == ["#x"]
    assert sent["h"]["x-goog-api-key"] == "user-key-123"
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(ai_client.AIError, match="Settings"):
        ai_client.call("hashtags", {"text": "Hi"})


def test_database_upkeep(tmp_path):
    from sqlalchemy import text as sql
    from app.config import Config
    from app.models import _engine, backup_sqlite
    with _engine.connect() as c:
        assert c.execute(sql("PRAGMA foreign_keys")).scalar() == 1
        assert c.execute(sql("PRAGMA journal_mode")).scalar() == "wal"
        assert 1 in {v for (v,) in c.execute(sql("SELECT version FROM schema_migrations"))}
    copy = backup_sqlite(Config.DATABASE_URL)
    assert copy.exists() and copy.stat().st_size > 0


def test_signup_limit(client):
    codes = [client.post("/api/auth/signup", json={"email": f"flood{i}@example.com", "password": "longenough1"}).status_code
             for i in range(11)]
    assert codes[:10] == [201] * 10 and codes[10] == 429


def test_rate_limit_windows_are_independent():
    from app import ratelimit
    assert all(ratelimit.allow("t:long", 2, 3600) for _ in range(2))
    assert ratelimit.allow("t:short", 5, 60)          # a different window must not reset the long one
    assert ratelimit.allow("t:long", 2, 3600) is False


def test_inline_queue_runs_in_request(client, auth, monkeypatch):
    """Vercel mode: no workers, the job finishes before the response is sent."""
    from app.config import Config
    monkeypatch.setattr(Config, "CELERY_EAGER", False)
    monkeypatch.setattr(Config, "QUEUE", "inline")
    monkeypatch.setattr(jobs.time if hasattr(jobs, "time") else __import__("time"), "sleep", lambda s: None)
    calls = []

    def flaky(kind, payload, request_id=None, api_key=None):
        calls.append(1)
        if len(calls) == 1:
            raise ai_client.AIUnavailable("busy")
        return {"captions": ["Inline"]}
    monkeypatch.setattr(jobs.ai_client, "call", flaky)
    job = client.post("/api/ai/captions", json={"topic": "x"}, headers=auth).json
    assert job["status"] == "done" and job["result"]["captions"] == ["Inline"] and job["attempts"] == 2


def test_due_posts_released_when_viewed(client, auth):
    p = client.post("/api/posts", json={"text": "Due", "status": "scheduled",
                                        "scheduledAt": (utcnow() - timedelta(minutes=5)).isoformat() + "Z"}, headers=auth).json
    listed = {x["id"]: x for x in client.get("/api/posts", headers=auth).json}
    assert listed[p["id"]]["status"] == "ready"


def test_config_and_stored_secret(client):
    cfg = client.get("/api/config").json
    assert cfg["siteUrl"] == "/" and cfg["storage"] == "database"
    from app.models import get_or_create_setting
    first = get_or_create_setting("demo", lambda: "one")
    assert get_or_create_setting("demo", lambda: "two") == first == "one"


class GResp:
    def __init__(self, status, body):
        self.status_code, self._b = status, body

    def json(self):
        return self._b


@pytest.fixture()
def google(monkeypatch):
    from app import google_auth
    from app.config import Config
    monkeypatch.setattr(Config, "GOOGLE_CLIENT_ID", "our-client.apps.googleusercontent.com")
    state = {"aud": "our-client.apps.googleusercontent.com",
             "profile": {"sub": "g-123", "email": "Meera@Gmail.com", "email_verified": True, "name": "Meera Rao",
                         "picture": "https://lh3.googleusercontent.com/a/photo"}}

    def get(url, params=None, headers=None, timeout=None):
        if url == google_auth.TOKENINFO_URL:
            return GResp(200, {"aud": state["aud"], "expires_in": "3599"}) if params["access_token"] == "good" else GResp(400, {})
        assert headers["Authorization"] == "Bearer good"
        return GResp(200, state["profile"])
    monkeypatch.setattr(google_auth.requests, "get", get)
    return state


def test_google_creates_then_logs_in(client, google):
    r = client.post("/api/auth/google", json={"accessToken": "good"})
    assert r.status_code == 201 and r.json["isNew"] is True
    u = r.json["user"]
    assert u["email"] == "meera@gmail.com" and u["name"] == "Meera Rao" and u["avatar"].startswith("https://") and u["google"]
    again = client.post("/api/auth/google", json={"accessToken": "good"})
    assert again.status_code == 200 and again.json["isNew"] is False and again.json["user"]["id"] == u["id"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {again.json['token']}"})
    assert me.json["hasPassword"] is False
    # a Google-only account cannot log in with a password
    pw = client.post("/api/auth/login", json={"email": "meera@gmail.com", "password": "anything1"})
    assert pw.status_code == 401 and "Google" in pw.json["error"]


def test_google_links_existing_account(client, google):
    client.post("/api/auth/signup", json={"email": "link@example.com", "password": "longenough1", "name": "Old"})
    google["profile"] = {**google["profile"], "sub": "g-link", "email": "link@example.com"}
    r = client.post("/api/auth/google", json={"accessToken": "good"})
    assert r.status_code == 200 and r.json["user"]["name"] == "Old" and r.json["user"]["google"]
    assert client.post("/api/auth/login", json={"email": "link@example.com", "password": "longenough1"}).status_code == 200


def test_google_rejects_bad_tokens(client, google):
    assert client.post("/api/auth/google", json={"accessToken": "stolen"}).status_code == 401
    google["aud"] = "someone-elses-app"
    r = client.post("/api/auth/google", json={"accessToken": "good"})
    assert r.status_code == 401 and "not made for SocialNinja" in r.json["error"]
    google["aud"] = "our-client.apps.googleusercontent.com"
    google["profile"] = {**google["profile"], "sub": "g-unverified", "email": "link2@example.com", "email_verified": False}
    client.post("/api/auth/signup", json={"email": "link2@example.com", "password": "longenough1"})
    assert client.post("/api/auth/google", json={"accessToken": "good"}).status_code == 409   # unverified email never takes over


def test_google_off_without_client_id(client):
    assert client.get("/api/config").json["googleClientId"] is None
    r = client.post("/api/auth/google", json={"accessToken": "x"})
    assert r.status_code == 400 and "not switched on" in r.json["error"]
