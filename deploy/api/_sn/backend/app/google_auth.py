"""Sign in with Google.

The browser opens Google's account chooser (Google Identity Services, popup) and gets a short-lived
access token. The server then:
  1. asks Google who the token was issued to, and refuses it unless it was issued to OUR client ID
     (stops tokens taken from other apps being replayed here);
  2. reads the person's profile (id, name, email, photo) from Google;
  3. logs into the matching account, links an existing account with the same verified email,
     or creates a new one.
Only GOOGLE_CLIENT_ID is needed (no client secret).
"""
import os

import requests

from .config import Config
from .errors import ApiError

TOKENINFO_URL = os.environ.get("GOOGLE_TOKENINFO_URL", "https://oauth2.googleapis.com/tokeninfo")
USERINFO_URL = os.environ.get("GOOGLE_USERINFO_URL", "https://openidconnect.googleapis.com/v1/userinfo")


def google_profile(access_token):
    if not Config.GOOGLE_CLIENT_ID:
        raise ApiError(400, "Google sign-in is not switched on for this site yet")
    if not access_token or len(access_token) > 4096:
        raise ApiError(400, "Google did not send a sign-in token. Please try again")
    try:
        info = requests.get(TOKENINFO_URL, params={"access_token": access_token}, timeout=10)
        if info.status_code != 200:
            raise ApiError(401, "Google sign-in expired. Please try again")
        data = info.json()
        if Config.GOOGLE_CLIENT_ID not in (data.get("aud"), data.get("azp")):
            raise ApiError(401, "That Google sign-in was not made for SocialNinja")
        prof = requests.get(USERINFO_URL, headers={"Authorization": f"Bearer {access_token}"}, timeout=10)
        if prof.status_code != 200:
            raise ApiError(401, "Could not read your Google profile. Please try again")
        p = prof.json()
    except requests.RequestException:
        raise ApiError(503, "Could not reach Google. Check your connection and try again")
    if not p.get("sub") or not p.get("email"):
        raise ApiError(400, "Google did not share your email address. Allow it and try again")
    verified = p.get("email_verified") in (True, "true")
    return {"sub": str(p["sub"]), "email": str(p["email"]).lower()[:254], "verified": verified,
            "name": str(p.get("name") or p.get("given_name") or "")[:100],
            "picture": str(p.get("picture") or "")[:500]}
