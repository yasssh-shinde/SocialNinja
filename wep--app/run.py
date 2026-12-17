"""Start SocialNinja on this computer: website + web app + API + AI + background jobs, in one process.

    python run.py            (start.bat / start.sh do this for you)

Data lives in data/socialninja.db (SQLite). A copy is saved in data/backups/ every day.
Optional settings go in a .env file next to this one (see .env.example); none are required.
"""
import os
import sys
import threading
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load_env(path):
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.split(" #")[0].strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            if v.strip():
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_env(ROOT / ".env")
sys.path.insert(0, str(ROOT / "backend"))



def build_app():
    from app import create_app
    from app.config import Config
    from app.models import backup_sqlite

    app = create_app()
    if Config.QUEUE == "local":
        from app import localqueue
        localqueue.start()
    backup_sqlite(Config.DATABASE_URL, Config.BACKUP_DAYS)
    return app, Config


if __name__ == "__main__":
    from waitress import serve

    app, Config = build_app()
    port = int(os.environ.get("PORT", "8000"))
    host = os.environ.get("HOST", "127.0.0.1")
    url = f"http://localhost:{port}"
    print(f"""
  SocialNinja is running.

    Website   {url}/
    Web app   {url}/app/
    Database  {Config.DATABASE_URL.replace('sqlite:///', '')}

  Keep this window open. Press Ctrl+C to stop.
""", flush=True)
    if not os.environ.get("NO_BROWSER"):
        threading.Timer(1.5, webbrowser.open, [url + "/"]).start()
    serve(app, host=host, port=port, threads=8, ident="socialninja")
