import uuid
from datetime import datetime, timezone

import logging
import sqlite3
from pathlib import Path

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text, create_engine, event, inspect, text
from sqlalchemy.exc import IntegrityError, OperationalError, ProgrammingError
from sqlalchemy.pool import NullPool
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, scoped_session, sessionmaker

# Web requests use the scoped Session; Celery tasks open their own with SessionFactory().
SessionFactory = sessionmaker(expire_on_commit=False)
Session = scoped_session(SessionFactory)


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)  # stored as naive UTC


def new_id():
    return uuid.uuid4().hex


def iso(dt):
    return dt.isoformat(timespec="seconds") + "Z" if dt else None


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=new_id)
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100), default="")
    password_hash: Mapped[str] = mapped_column(String(255))
    gemini_key: Mapped[str | None] = mapped_column(String(200), nullable=True)  # the user's own free Gemini key
    google_sub: Mapped[str | None] = mapped_column(String(64), nullable=True, unique=True, index=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    def to_dict(self):
        from .config import Config
        return {"id": self.id, "email": self.email, "name": self.name, "createdAt": iso(self.created_at),
                "avatar": self.avatar_url, "google": bool(self.google_sub), "hasPassword": not self.password_hash.startswith("!"),
                "hasAiKey": bool(self.gemini_key), "aiReady": bool(self.gemini_key) or Config.SERVER_AI_KEY}


class Brand(Base):
    __tablename__ = "brands"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    industry: Mapped[str] = mapped_column(String(300), default="")
    audience: Mapped[str] = mapped_column(String(300), default="")
    tone: Mapped[str] = mapped_column(String(100), default="friendly")
    location: Mapped[str] = mapped_column(String(200), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    FIELDS = ("name", "industry", "audience", "tone", "location")

    def to_dict(self):
        return {"id": self.id, **{f: getattr(self, f) for f in self.FIELDS}, "createdAt": iso(self.created_at)}

    def context(self):
        return {f: getattr(self, f) for f in self.FIELDS}


class Post(Base):
    __tablename__ = "posts"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    brand_id: Mapped[str | None] = mapped_column(ForeignKey("brands.id", ondelete="SET NULL"), nullable=True)
    text: Mapped[str] = mapped_column(Text, default="")
    platforms: Mapped[list] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(20), default="draft", index=True)
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, index=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    image_idea: Mapped[str] = mapped_column(String(500), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    def to_dict(self):
        return {
            "id": self.id, "brandId": self.brand_id, "text": self.text, "platforms": self.platforms or [],
            "status": self.status, "scheduledAt": iso(self.scheduled_at), "publishedAt": iso(self.published_at),
            "score": self.score, "imageIdea": self.image_idea,
            "createdAt": iso(self.created_at), "updatedAt": iso(self.updated_at),
        }


class Job(Base):
    """One background AI task. The API creates it, a Celery worker fills in the result."""
    __tablename__ = "jobs"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(20), default="queued")  # queued, running, done, failed
    input: Mapped[dict] = mapped_column(JSON, default=dict)
    result: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    error: Mapped[str | None] = mapped_column(String(500), nullable=True)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    def to_dict(self):
        return {
            "id": self.id, "kind": self.kind, "status": self.status, "result": self.result, "error": self.error,
            "attempts": self.attempts, "createdAt": iso(self.created_at), "updatedAt": iso(self.updated_at),
        }


class Contact(Base):
    """Messages sent from the website's contact form."""
    __tablename__ = "contacts"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(254))
    topic: Mapped[str] = mapped_column(String(100), default="")
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)


class AppSetting(Base):
    """Server-wide values the app creates for itself (e.g. the key that signs login tokens)."""
    __tablename__ = "app_settings"
    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[str] = mapped_column(Text)


def get_or_create_setting(key, make):
    with SessionFactory() as s:
        row = s.get(AppSetting, key)
        if row:
            return row.value
        s.add(AppSetting(key=key, value=make()))
        try:
            s.commit()
        except IntegrityError:          # another server instance created it at the same moment
            s.rollback()
        return s.get(AppSetting, key).value


class SchemaVersion(Base):
    __tablename__ = "schema_migrations"
    version: Mapped[int] = mapped_column(Integer, primary_key=True)
    applied_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


# ---------- migrations: each runs once, in order, and is recorded in schema_migrations ----------
def _add_column(conn, table, column, ddl):
    if column not in {c["name"] for c in inspect(conn).get_columns(table)}:
        conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}"))


MIGRATIONS = [
    (1, "users.gemini_key", lambda c: _add_column(c, "users", "gemini_key", "VARCHAR(200)")),
    (2, "users.google_sub + avatar_url", lambda c: (
        _add_column(c, "users", "google_sub", "VARCHAR(64)"),
        _add_column(c, "users", "avatar_url", "VARCHAR(500)"),
        c.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_google_sub ON users (google_sub)")))),
]


def migrate(engine):
    log = logging.getLogger("db")
    with engine.connect() as conn:
        done = {v for (v,) in conn.execute(text("SELECT version FROM schema_migrations"))}
    for version, name, fn in MIGRATIONS:
        if version in done:
            continue
        try:
            with engine.begin() as conn:
                fn(conn)
                conn.execute(text("INSERT INTO schema_migrations (version, applied_at) VALUES (:v, :t)"),
                             {"v": version, "t": utcnow().isoformat(sep=" ")})
            log.info("Database migration %s applied: %s", version, name)
        except (IntegrityError, OperationalError, ProgrammingError):
            # another server instance applied it at the same moment
            with engine.connect() as conn:
                if not conn.execute(text("SELECT 1 FROM schema_migrations WHERE version = :v"), {"v": version}).first():
                    raise


def _sqlite_pragmas(dbapi_conn, _):
    cur = dbapi_conn.cursor()
    cur.execute("PRAGMA foreign_keys=ON")      # enforce relations (cascade / set null)
    cur.execute("PRAGMA journal_mode=WAL")     # safe concurrent reads while writing
    cur.execute("PRAGMA synchronous=NORMAL")
    cur.execute("PRAGMA busy_timeout=5000")    # wait instead of failing when another thread writes
    cur.close()


def sqlite_path(url):
    return Path(url.split("sqlite:///", 1)[1]) if url.startswith("sqlite:///") else None


_engine = None


def init_db(url):
    global _engine
    if _engine is not None:
        return _engine
    path = sqlite_path(url)
    if path:
        path.parent.mkdir(parents=True, exist_ok=True)
        _engine = create_engine(url, connect_args={"check_same_thread": False, "timeout": 10})
        event.listen(_engine, "connect", _sqlite_pragmas)
    else:
        from .config import ON_VERCEL
        # Serverless instances freeze between requests: open a fresh connection each time there.
        _engine = create_engine(url, poolclass=NullPool) if ON_VERCEL else create_engine(url, pool_pre_ping=True)
    SessionFactory.configure(bind=_engine)
    try:
        Base.metadata.create_all(_engine)
    except (IntegrityError, OperationalError, ProgrammingError):
        Base.metadata.create_all(_engine)       # lost a race with another instance creating tables; retry
    migrate(_engine)
    return _engine


def backup_sqlite(url, keep_days=14):
    """Copy the SQLite database to data/backups/socialninja-YYYY-MM-DD.db (once a day) and prune old copies."""
    path = sqlite_path(url)
    if not path or not path.exists():
        return None
    folder = path.parent / "backups"
    folder.mkdir(exist_ok=True)
    target = folder / f"{path.stem}-{datetime.now():%Y-%m-%d}.db"
    if not target.exists():
        src, dst = sqlite3.connect(path), sqlite3.connect(target)
        try:
            src.backup(dst)                     # consistent copy even while the app is writing
        finally:
            dst.close()
            src.close()
        logging.getLogger("db").info("Database backed up to %s", target.name)
    copies = sorted(folder.glob(f"{path.stem}-*.db"))
    for old in copies[:-keep_days]:
        old.unlink()
    return target
