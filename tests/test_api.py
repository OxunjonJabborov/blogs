import asyncio
import os

from sqlalchemy import update

from database import async_session
from models import Author
from tests.conftest import login, register


def make_admin(username):
    async def _update():
        async with async_session() as session:
            await session.execute(update(Author).where(Author.username == username).values(role="admin"))
            await session.commit()
    asyncio.run(_update())


def create_blog(client, headers, title="Salom"):
    return client.post("/api/blogs/", json={"title": title, "content": "Matn"}, headers=headers)


# --- Mualliflar ---

def test_register_returns_author(client):
    response = register(client)
    assert response.status_code == 200
    body = response.json()
    assert body["username"] == "ali"
    assert body["role"] == "user"
    assert body["author_avatar"] is None
    assert "password" not in body and "hashed_password" not in body


def test_register_duplicate_username(client):
    register(client)
    response = register(client, email="boshqa@example.com")
    assert response.status_code == 400
    assert response.json()["detail"] == "Bunday muallif allaqachon mavjud..."


def test_register_duplicate_email(client):
    register(client)
    response = register(client, username="vali")
    assert response.status_code == 400
    assert response.json()["detail"] == "Bu email bilan muallif allaqachon mavjud..."


def test_login_unknown_user(client):
    response = client.post("/api/authors/login", data={"username": "yoq", "password": "x"})
    assert response.status_code == 400


def test_login_wrong_password(client):
    register(client)
    response = client.post("/api/authors/login", data={"username": "ali", "password": "notogri"})
    assert response.status_code == 400


def test_me(client):
    register(client)
    response = client.get("/api/authors/me", headers=login(client))
    assert response.status_code == 200
    assert response.json()["username"] == "ali"


def test_me_with_bad_token(client):
    response = client.get("/api/authors/me", headers={"Authorization": "Bearer yaroqsiz"})
    assert response.status_code == 401


def test_list_authors(client):
    register(client)
    register(client, username="vali", email="vali@example.com")
    response = client.get("/api/authors/")
    assert [a["username"] for a in response.json()] == ["ali", "vali"]


def test_role_endpoints(client):
    register(client)
    headers = login(client)
    assert client.get("/api/authors/admin-only", headers=headers).status_code == 403
    response = client.get("/api/authors/user-or-admin", headers=headers)
    assert response.json() == {"msg": "ali kirildi"}

    make_admin("ali")
    assert client.get("/api/authors/admin-only", headers=headers).json() == {"msg": "Admin kirildi"}


def test_update_role(client):
    register(client)
    register(client, username="vali", email="vali@example.com")
    make_admin("ali")
    headers = login(client)

    response = client.put("/api/authors/update_role/2", params={"new_role": "admin"}, headers=headers)
    assert response.json() == {"msg": "vali ning roli admin ga o'zgartirildi"}
    assert client.put("/api/authors/update_role/99", params={"new_role": "admin"}, headers=headers).status_code == 404
    assert client.put("/api/authors/update_role/2", params={"new_role": "admin"}, headers=login(client, "vali")).status_code == 200


def test_upload_avatar(client):
    register(client)
    headers = login(client)
    response = client.post(
        "/api/authors/upload_avatar/",
        files={"file": ("rasm.png", b"\x89PNG data", "image/png")},
        headers=headers,
    )
    assert response.status_code == 200
    avatar_url = response.json()["avatar_url"]
    assert avatar_url == "/uploads/1_avatar.png"
    assert client.get(avatar_url).content == b"\x89PNG data"
    assert client.get("/api/authors/me", headers=headers).json()["author_avatar"] == avatar_url
    os.remove(avatar_url.lstrip("/"))


# --- Bloglar ---

def test_blog_crud(client):
    register(client)
    headers = login(client)

    created = create_blog(client, headers).json()
    assert created["title"] == "Salom"
    assert created["like"] == 0
    assert created["author_id"] == 1

    blog_id = created["id"]
    assert client.get(f"/api/blogs/id/{blog_id}").json()["title"] == "Salom"
    assert client.get("/api/blogs/title/alo").json()["id"] == blog_id
    assert len(client.get("/api/blogs/").json()) == 1

    updated = client.put(f"/api/blogs/{blog_id}", json={"title": "Yangi"}, headers=headers).json()
    assert updated["title"] == "Yangi"
    assert updated["content"] == "Matn"

    response = client.delete(f"/api/blogs/{blog_id}", headers=headers)
    assert response.json() == {"detail": f"{blog_id} raqamli blog o'chirildi..."}
    assert client.get(f"/api/blogs/id/{blog_id}").status_code == 404


def test_blog_not_found(client):
    register(client)
    headers = login(client)
    assert client.get("/api/blogs/id/5").json() == {"detail": "5 raqamli blog topilmadi..."}
    assert client.put("/api/blogs/5", json={}, headers=headers).status_code == 404
    assert client.delete("/api/blogs/5", headers=headers).status_code == 404
    assert client.get("/api/blogs/title/yoq").json() == {"detail": "yoq nomli blog topilmadi..."}


def test_blog_requires_auth(client):
    assert client.post("/api/blogs/", json={"title": "a", "content": "b"}).status_code == 401


def test_only_owner_or_admin_can_modify_blog(client):
    register(client)
    register(client, username="vali", email="vali@example.com")
    blog_id = create_blog(client, login(client)).json()["id"]

    stranger = login(client, "vali")
    assert client.put(f"/api/blogs/{blog_id}", json={"title": "x"}, headers=stranger).status_code == 403
    assert client.delete(f"/api/blogs/{blog_id}", headers=stranger).status_code == 403

    make_admin("vali")
    assert client.put(f"/api/blogs/{blog_id}", json={"title": "x"}, headers=stranger).status_code == 200


def test_token_with_non_numeric_subject_is_401(client):
    import security
    token = security.create_access_token(data={"sub": "abc"})
    response = client.get("/api/authors/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_register_cannot_choose_own_role(client):
    response = client.post("/api/authors/", json={
        "username": "hacker", "password": "secret123", "email": "h@example.com",
        "first_name": "H", "last_name": "K", "role": "admin",
    })
    assert response.json()["role"] == "user"


def test_upload_avatar_rejects_non_images(client):
    register(client)
    response = client.post(
        "/api/authors/upload_avatar/",
        files={"file": ("xss.html", b"<script>alert(1)</script>", "text/html")},
        headers=login(client),
    )
    assert response.status_code == 400
    assert not os.path.exists("uploads/1_avatar.html")


def test_register_rejects_invalid_email(client):
    assert register(client, email="email-emas").status_code == 422
    assert register(client, email="a" * 95 + "@example.com").status_code == 422
