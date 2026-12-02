import io
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.enums import UserRole
from app.models.user import User


def _create_user_and_login(
    client: TestClient, db: Session, email: str, role: UserRole
) -> tuple[str, dict[str, str]]:
    user = User(
        email=email,
        full_name="Test Account",
        password_hash=get_password_hash("password123"),
        role=role,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    res = client.post(
        "/api/v1/login/access-token",
        data={"username": email, "password": "password123"},
    )
    assert res.status_code == 200
    token = res.json()["access_token"]
    return str(user.id), {"Authorization": f"Bearer {token}"}


def test_admin_book_crud_and_cover_upload(
    client: TestClient, db: Session, tmp_path, monkeypatch
) -> None:
    monkeypatch.chdir(tmp_path)
    _, admin_headers = _create_user_and_login(
        client, db, "admin_crud@example.com", UserRole.ADMIN
    )

    # Create book
    create_res = client.post(
        "/api/v1/books/",
        json={
            "isbn": "978-1-23-456789-0",
            "title": "DevOps Handbook",
            "author": "Gene Kim",
            "publisher": "IT Revolution",
            "category": "DevOps",
            "content": "Initial chapter content",
            "published_year": 2021,
            "total_copies": 3,
            "available_copies": 3,
        },
        headers=admin_headers,
    )
    assert create_res.status_code == 201
    assert create_res.json()["content"] == "Initial chapter content"
    book_id = create_res.json()["id"]

    # Duplicate ISBN -> 400
    dup_res = client.post(
        "/api/v1/books/",
        json={
            "isbn": "978-1-23-456789-0",
            "title": "DevOps Handbook",
            "author": "Gene Kim",
            "publisher": "IT Revolution",
            "category": "DevOps",
            "published_year": 2021,
            "total_copies": 1,
            "available_copies": 1,
        },
        headers=admin_headers,
    )
    assert dup_res.status_code == 400

    # Get & Update book
    get_res = client.get(f"/api/v1/books/{book_id}")
    assert get_res.status_code == 200
    upd_res = client.put(
        f"/api/v1/books/{book_id}",
        json={"content": "Updated chapter content"},
        headers=admin_headers,
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["content"] == "Updated chapter content"

    # Upload cover (local fallback)
    cover_res = client.post(
        f"/api/v1/books/{book_id}/cover",
        files={"file": ("cover.png", io.BytesIO(b"fake-png-bytes"), "image/png")},
        headers=admin_headers,
    )
    assert cover_res.status_code == 200
    assert f"/static/covers/{book_id}.png" in cover_res.json()["cover_image_url"]

    # Invalid cover type -> 400
    bad_cover = client.post(
        f"/api/v1/books/{book_id}/cover",
        files={"file": ("notes.txt", io.BytesIO(b"plain text"), "text/plain")},
        headers=admin_headers,
    )
    assert bad_cover.status_code == 400

    # Delete book & verify 404
    del_res = client.delete(f"/api/v1/books/{book_id}", headers=admin_headers)
    assert del_res.status_code == 200
    assert client.get(f"/api/v1/books/{book_id}").status_code == 404


def test_borrow_return_and_user_management(client: TestClient, db: Session) -> None:
    _, admin_headers = _create_user_and_login(
        client, db, "admin_mgr@example.com", UserRole.ADMIN
    )
    member_id, member_headers = _create_user_and_login(
        client, db, "member_mgr@example.com", UserRole.MEMBER
    )

    book_res = client.post(
        "/api/v1/books/",
        json={
            "isbn": "978-9-87-654321-0",
            "title": "Site Reliability Engineering",
            "author": "Betsy Beyer",
            "publisher": "O'Reilly",
            "category": "SRE",
            "published_year": 2016,
            "total_copies": 2,
            "available_copies": 2,
        },
        headers=admin_headers,
    )
    assert book_res.status_code == 201
    book_id = book_res.json()["id"]

    # Borrow and return
    borrow_res = client.post(
        "/api/v1/borrow/",
        json={"book_id": book_id, "days_to_borrow": 7},
        headers=member_headers,
    )
    assert borrow_res.status_code == 200
    record_id = borrow_res.json()["id"]

    admin_hist = client.get("/api/v1/borrow/", headers=admin_headers)
    assert admin_hist.status_code == 200
    assert len(admin_hist.json()) == 1

    ret_res = client.post(f"/api/v1/borrow/{record_id}/return", headers=member_headers)
    assert ret_res.status_code == 200
    assert ret_res.json()["status"] == "returned"

    # Update self & admin user lookups
    me_upd = client.put(
        "/api/v1/users/me",
        json={"full_name": "Updated Reader"},
        headers=member_headers,
    )
    assert me_upd.status_code == 200
    assert me_upd.json()["full_name"] == "Updated Reader"

    users_list = client.get("/api/v1/users/", headers=admin_headers)
    assert users_list.status_code == 200
    assert len(users_list.json()) >= 2

    user_detail = client.get(f"/api/v1/users/{member_id}", headers=admin_headers)
    assert user_detail.status_code == 200
    assert user_detail.json()["email"] == "member_mgr@example.com"
