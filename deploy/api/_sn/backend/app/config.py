import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent          # wep--app/backend
PROJECT_DIR = BASE_DIR.parent                                # wep--app
ON_VERCEL = bool(os.environ.get("VERCEL"))
DATA_DIR = Path(os.environ.get("DATA_DIR", "/tmp/socialninja" if ON_VERCEL else PROJECT_DIR / "data"))

PLATFORM_LIMITS = {
    "Instagram": 2200,
    "Facebook": 63206,
    "LinkedIn": 3000,
    "X": 280,
    "Threads": 500,
    "TikTok": 2200,
}
POST_STATUSES = ("draft", "scheduled", "ready", "published")


# Hosted databases name their URL differently (Heroku, Vercel Postgres / Neon, Supabase...).
_DB_VARS = ("DATABASE_URL", "POSTGRES_URL", "POSTGRES_PRISMA_URL", "NEON_DATABASE_URL")


def _database_url():
    url = next((os.environ[v] for v in _DB_VARS if os.environ.get(v)), "")
    url = url or f"sqlite:///{(DATA_DIR / 'socialninja.db').as_posix()}"
    # Many hosts still hand out postgres:// URLs, which SQLAlchemy 2 refuses.
    if url.startswith("postgres://"):
        url = "postgresql+psycopg2://" + url[len("postgres://"):]
    return url


def _first_dir(*paths):
    for p in paths:
        if p and (Path(p) / "index.html").exists():
            return Path(p)
    return Path(paths[-1])


class Config:
    ENV = os.environ.get("APP_ENV", "development")
    SECRET_KEY = os.environ.get("SECRET_KEY", "")
    DATABASE_URL = _database_url()

    # Queue: with REDIS_URL set, AI jobs go through Celery + Redis (Docker, Heroku).
    # Without it, a built-in background queue inside the server does the same work (zero setup).
    REDIS_URL = os.environ.get("REDIS_URL", "")
    # celery: Redis + workers. local: built-in background threads. inline: inside the request (serverless hosts).
    QUEUE = "celery" if REDIS_URL else "inline" if ON_VERCEL else "local"
    # On Vercel without a database the SQLite file lives in /tmp and can be wiped at any time.
    TEMP_STORAGE = ON_VERCEL and DATABASE_URL.startswith("sqlite")
    CELERY_EAGER = os.environ.get("CELERY_EAGER") == "1"   # tests only

    # AI: with AI_SERVICE_URL set, the separate ai-service is called over HTTP.
    # Without it, the same ai-service code runs inside this process.
    AI_SERVICE_URL = os.environ.get("AI_SERVICE_URL", "").rstrip("/")
    AI_SERVICE_TOKEN = os.environ.get("AI_SERVICE_TOKEN", "")
    SERVER_AI_KEY = bool(os.environ.get("GEMINI_API_KEY"))
    AI_JOBS_PER_MINUTE = int(os.environ.get("AI_JOBS_PER_MINUTE", "20"))

    # "Sign in with Google": an OAuth Client ID (Web application) from Google Cloud. No secret needed.
    GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
    JWT_HOURS = int(os.environ.get("JWT_HOURS", "72"))
    CORS_ORIGINS = [o.strip() for o in os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip()]
    FRONTEND_DIST = Path(os.environ.get("FRONTEND_DIST", PROJECT_DIR / "frontend" / "dist"))
    # The marketing website is served at "/" (the app lives at "/app/").
    WEBSITE_DIR = _first_dir(os.environ.get("WEBSITE_DIR"), PROJECT_DIR / "website", PROJECT_DIR.parent / "website")
    BACKUP_DAYS = int(os.environ.get("BACKUP_DAYS", "14"))
    # Where the app's "Website" and "Log out" links go. On the Vercel deploy the site lives at /website/.
    SITE_URL = os.environ.get("SITE_URL", "/website/" if ON_VERCEL else "/")

    @classmethod
    def load_secret(cls):
        """Use SECRET_KEY if given, otherwise a random key made once and kept in the database,
        so logins keep working across restarts and server instances with nothing to configure."""
        if not cls.SECRET_KEY:
            import secrets
            from .models import get_or_create_setting
            cls.SECRET_KEY = get_or_create_setting("secret_key", lambda: secrets.token_hex(32))
