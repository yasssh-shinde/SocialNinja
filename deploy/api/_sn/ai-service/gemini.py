"""Minimal Google Gemini REST client (free tier works: create a key at https://aistudio.google.com/apikey)."""
import contextvars
import json
import os
import re

import requests

BASE_URL = os.environ.get("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com").rstrip("/")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
# A user's own key for the current request; falls back to the server's GEMINI_API_KEY.
KEY = contextvars.ContextVar("gemini_key", default=None)


class GeminiError(Exception):
    def __init__(self, message, status=502, retryable=False):
        super().__init__(message)
        self.message, self.status, self.retryable = message, status, retryable


def _parse_json(text):
    text = text.strip()
    fenced = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, re.S)
    if fenced:
        text = fenced.group(1)
    try:
        data = json.loads(text)
    except ValueError:
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end <= start:
            raise GeminiError("Gemini sent back something we could not read. Please try again.", 502, True)
        try:
            data = json.loads(text[start:end + 1])
        except ValueError:
            raise GeminiError("Gemini sent back something we could not read. Please try again.", 502, True)
    if not isinstance(data, dict):
        raise GeminiError("Gemini sent back something we could not read. Please try again.", 502, True)
    return data


def generate_json(system, prompt, temperature=0.8, max_tokens=4096, timeout=60):
    key = KEY.get() or os.environ.get("GEMINI_API_KEY", "")
    if not key:
        raise GeminiError("AI is not switched on yet. Add your free Gemini key under Settings.", 501, False)
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_tokens,
            "responseMimeType": "application/json",
        },
    }
    try:
        r = requests.post(f"{BASE_URL}/v1beta/models/{MODEL}:generateContent", json=body,
                          headers={"x-goog-api-key": key}, timeout=timeout)
    except requests.Timeout:
        raise GeminiError("Gemini took too long to answer.", 504, True)
    except requests.ConnectionError:
        raise GeminiError("Could not reach Gemini.", 503, True)

    try:
        data = r.json()
    except ValueError:
        data = {}
    if r.status_code == 429:
        raise GeminiError("The free Gemini quota is used up for the moment. Try again in a minute.", 503, True)
    if r.status_code >= 500:
        raise GeminiError("Gemini is busy right now.", 503, True)
    if not r.ok:
        detail = (data.get("error") or {}).get("message") or f"HTTP {r.status_code}"
        if "API key" in detail or r.status_code in (401, 403):
            raise GeminiError("Gemini did not accept the API key. Check it under Settings.", 502, False)
        raise GeminiError(f"Gemini refused the request: {detail}"[:400], 502, False)

    if (data.get("promptFeedback") or {}).get("blockReason"):
        raise GeminiError("Gemini would not write about this. Try wording the topic differently.", 422, False)
    candidates = data.get("candidates") or []
    if not candidates:
        raise GeminiError("Gemini returned no answer. Please try again.", 502, True)
    cand = candidates[0]
    text = "".join(p.get("text", "") for p in (cand.get("content") or {}).get("parts", []) if not p.get("thought"))
    if not text.strip():
        if cand.get("finishReason") == "SAFETY":
            raise GeminiError("Gemini would not write about this. Try wording the topic differently.", 422, False)
        raise GeminiError("Gemini returned an empty answer. Please try again.", 502, True)
    return _parse_json(text)
