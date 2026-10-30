import asyncio
import os
import tempfile

import pytest

_tmp_dir = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{_tmp_dir}/test.sqlite3"
os.environ.setdefault("SECRET_KEY", "test-secret-key-test-secret-key-1234")

from fastapi.testclient import TestClient  # noqa: E402

from database import Base, engine  # noqa: E402
from main import app  # noqa: E402
import routes.authors  # noqa: E402


async def _reset_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)


@pytest.fixture
def client(monkeypatch):
    asyncio.run(_reset_db())
    monkeypatch.setattr(routes.authors, "send_welcome_email", lambda email: None)
    with TestClient(app) as test_client:
        yield test_client


def register(client, username="ali", email="ali@example.com", password="secret123"):
    return client.post("/api/authors/", json={
        "username": username,
        "password": password,
        "email": email,
        "first_name": "Ali",
        "last_name": "Valiyev",
    })


def login(client, username="ali", password="secret123"):
    response = client.post("/api/authors/login", data={"username": username, "password": password})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
