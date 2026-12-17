import json
import os
import sys
from pathlib import Path

os.environ["AI_SERVICE_TOKEN"] = "svc-token"
os.environ["GEMINI_API_KEY"] = "test-key"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest  # noqa: E402

import app as service  # noqa: E402
import gemini  # noqa: E402

H = {"X-Service-Token": "svc-token"}


class Resp:
    def __init__(self, status, body):
        self.status_code, self._b, self.ok = status, body, status < 400

    def json(self):
        return self._b


def answer(obj, fenced=False):
    text = json.dumps(obj)
    if fenced:
        text = f"```json\n{text}\n```"
    return Resp(200, {"candidates": [{"content": {"parts": [{"text": text}]}, "finishReason": "STOP"}]})


@pytest.fixture()
def client():
    return service.app.test_client()


@pytest.fixture()
def gem(monkeypatch):
    sent = {}

    def install(resp):
        def post(url, json=None, headers=None, timeout=None):
            sent.update(url=url, body=json, headers=headers)
            if isinstance(resp, Exception):
                raise resp
            return resp
        monkeypatch.setattr(gemini.requests, "post", post)
        return sent
    return install


def test_token_required(client):
    assert client.post("/v1/captions", json={"topic": "x"}).status_code == 401
    assert client.get("/health").json["configured"] is True


def test_captions_request_shape(client, gem):
    sent = gem(answer({"captions": ["a" * 400, "b", "c"]}, fenced=True))
    r = client.post("/v1/captions", json={"topic": "Diwali sale", "platform": "X", "limit": 280,
                                          "brand": {"name": "Chai Corner", "location": "Pune"}}, headers=H)
    assert r.status_code == 200
    assert len(r.json["captions"][0]) == 280
    assert sent["headers"]["x-goog-api-key"] == "test-key"
    assert sent["url"].endswith(f"/models/{gemini.MODEL}:generateContent")
    assert sent["body"]["generationConfig"]["responseMimeType"] == "application/json"
    assert "Chai Corner" in sent["body"]["systemInstruction"]["parts"][0]["text"]


@pytest.mark.parametrize("resp,status,retry", [
    (Resp(429, {"error": {"message": "quota"}}), 503, True),
    (Resp(500, {}), 503, True),
    (Resp(400, {"error": {"message": "API key not valid"}}), 502, False),
    (Resp(200, {"promptFeedback": {"blockReason": "SAFETY"}}), 422, False),
    (Resp(200, {"candidates": [{"content": {"parts": [{"text": "not json"}]}}]}), 502, True),
])
def test_gemini_errors(client, gem, resp, status, retry):
    gem(resp)
    r = client.post("/v1/score", json={"text": "Hello"}, headers=H)
    assert r.status_code == status and r.json["retryable"] is retry


def test_timeout_and_missing_key(client, gem, monkeypatch):
    gem(gemini.requests.Timeout())
    assert client.post("/v1/hashtags", json={"text": "Hi"}, headers=H).json["retryable"] is True
    monkeypatch.delenv("GEMINI_API_KEY")
    r = client.post("/v1/hashtags", json={"text": "Hi"}, headers=H)
    assert r.status_code == 501 and r.json["retryable"] is False


def test_bad_input(client):
    assert client.post("/v1/captions", json={}, headers=H).status_code == 400
    assert client.post("/v1/nope", json={}, headers=H).status_code == 404


def test_plan(client, gem):
    sent = gem(answer({"posts": [{"day": 0, "time": "10:00", "caption": "Hi", "imageIdea": "x"}]}))
    r = client.post("/v1/plan", json={"weeks": 2, "perWeek": 3, "platforms": ["Instagram"], "brand": {"name": "B"}}, headers=H)
    assert r.json["posts"][0]["caption"] == "Hi"
    assert "Create 6 posts" in sent["body"]["contents"][0]["parts"][0]["text"]
