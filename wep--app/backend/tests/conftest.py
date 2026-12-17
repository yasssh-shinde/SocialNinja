import os
import sys
import tempfile
from pathlib import Path

# Configure before the app is imported: temp SQLite, tasks run inline, no Redis needed.
_tmp = tempfile.mkdtemp(prefix="sn-test-")
os.environ.update({
    "DATABASE_URL": f"sqlite:///{Path(_tmp) / 'test.db'}",
    "CELERY_EAGER": "1",
    "SECRET_KEY": "test-secret-key-that-is-long-enough-123",
    "AI_SERVICE_URL": "http://ai.test",
    "AI_JOBS_PER_MINUTE": "1000",
    "FRONTEND_DIST": str(Path(_tmp) / "no-dist"),
    "DATA_DIR": _tmp,
})
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest  # noqa: E402

from app import create_app  # noqa: E402


@pytest.fixture(scope="session")
def app():
    return create_app()


_n = [0]


@pytest.fixture()
def client(app):
    # each test gets its own client IP so the per-IP sign-up limit doesn't carry across tests
    _n[0] += 1
    c = app.test_client()
    c.environ_base["REMOTE_ADDR"] = f"10.0.{_n[0] // 250}.{_n[0] % 250 + 1}"
    return c


@pytest.fixture()
def auth(client):
    _n[0] += 1
    r = client.post("/api/auth/signup", json={"email": f"user{_n[0]}@example.com", "password": "correct-horse", "name": "Test"})
    assert r.status_code == 201, r.json
    return {"Authorization": f"Bearer {r.json['token']}"}
