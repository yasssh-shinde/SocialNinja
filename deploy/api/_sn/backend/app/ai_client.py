"""Calls the AI service.

- AI_SERVICE_URL set (Docker, Heroku): HTTP call to the separate ai-service microservice.
- Not set (zero-setup local run): the same ai-service code is loaded and run inside this process.
"""
import importlib.util
import sys
import threading

import requests

from .config import PROJECT_DIR, Config


class AIError(Exception):
    """The AI service answered but refused the request. Retrying will not help."""


class AIUnavailable(Exception):
    """The AI service is down, overloaded or out of free quota. Worth retrying later."""


_local, _lock = None, threading.Lock()


def _local_service():
    global _local
    with _lock:
        if _local is None:
            folder = PROJECT_DIR / "ai-service"
            if str(folder) not in sys.path:
                sys.path.insert(0, str(folder))       # for its "import gemini" / "logging_setup"
            spec = importlib.util.spec_from_file_location("sn_ai_service", folder / "app.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            _local = module
    return _local


def _call_local(kind, payload, api_key):
    svc = _local_service()
    fn = svc.TOOLS.get(kind)
    if fn is None:
        raise AIError("Unknown AI tool")
    token = svc.gemini.KEY.set(api_key) if api_key else None
    try:
        return fn(payload)
    except svc.BadInput as e:
        raise AIError(str(e))
    except svc.gemini.GeminiError as e:
        raise (AIUnavailable if e.retryable else AIError)(e.message)
    finally:
        if token is not None:
            svc.gemini.KEY.reset(token)


def call(kind, payload, request_id=None, api_key=None, timeout=150):
    if not Config.AI_SERVICE_URL:
        return _call_local(kind, payload, api_key)
    headers = {"Content-Type": "application/json"}
    if Config.AI_SERVICE_TOKEN:
        headers["X-Service-Token"] = Config.AI_SERVICE_TOKEN
    if request_id:
        headers["X-Request-ID"] = request_id
    if api_key:
        headers["X-Gemini-Key"] = api_key
    try:
        r = requests.post(f"{Config.AI_SERVICE_URL}/v1/{kind}", json=payload, headers=headers, timeout=timeout)
    except (requests.ConnectionError, requests.Timeout) as e:
        raise AIUnavailable(f"AI service unreachable: {e.__class__.__name__}") from e
    try:
        body = r.json()
    except ValueError:
        body = {}
    if r.ok:
        return body
    message = str(body.get("error") or f"AI service error {r.status_code}")[:400]
    if body.get("retryable", r.status_code in (429, 502, 503, 504)):
        raise AIUnavailable(message)
    raise AIError(message)
