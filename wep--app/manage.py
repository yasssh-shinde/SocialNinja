"""Small admin tasks for the local database.

    python manage.py backup        save a copy of the database now (data/backups/)
    python manage.py contacts      show messages sent from the website's contact form
    python manage.py users         list accounts
    python manage.py stats         row counts per table
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import run  # noqa: E402,F401  (loads .env and paths; does not start the server)
from app.config import Config  # noqa: E402
from app.models import Brand, Contact, Job, Post, SessionFactory, User, backup_sqlite, init_db  # noqa: E402


def main(cmd):
    init_db(Config.DATABASE_URL)
    with SessionFactory() as s:
        if cmd == "backup":
            print("Saved", backup_sqlite(Config.DATABASE_URL, Config.BACKUP_DAYS) or "nothing (not a SQLite database)")
        elif cmd == "contacts":
            rows = s.query(Contact).order_by(Contact.created_at.desc()).limit(50).all()
            for c in rows:
                print(f"{c.created_at:%Y-%m-%d %H:%M}  {c.name} <{c.email}>  [{c.topic}]\n    {c.message}\n")
            print(f"{len(rows)} message(s)")
        elif cmd == "users":
            for u in s.query(User).order_by(User.created_at):
                print(f"{u.created_at:%Y-%m-%d}  {u.email}  {u.name}  AI key: {'yes' if u.gemini_key else 'no'}")
        elif cmd == "stats":
            for model in (User, Brand, Post, Job, Contact):
                print(f"{model.__tablename__:10} {s.query(model).count()}")
        else:
            print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
