from datetime import datetime, timedelta, timezone
from uuid import UUID
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.books import Book
from app.models.borrowrecord import BorrowRecord
from app.models.enums import Status, UserRole
from app.models.user import User


def _seed_user_and_book(db: Session) -> tuple[str, str]:
    user = User(
        email="reader@example.com",
        full_name="Reader One",
        password_hash=get_password_hash("readerpass123"),
        role=UserRole.MEMBER,
        is_active=True,
    )
    book = Book(
        isbn="978-0-12-345678-9",
        title="The Cloud Chronicle",
        author="A. Architect",
        publisher="LibOps Press",
        category="Technology",
        description="A story about resilient systems.",
        content="Chapter 1\n\nEvery resilient system starts with small, verifiable steps.",
        published_year=2026,
        total_copies=2,
        available_copies=2,
    )
    db.add(user)
    db.add(book)
    db.commit()
    db.refresh(book)
    return user.email, str(book.id)


def _login_headers(client: TestClient, email: str, password: str) -> dict[str, str]:
    r = client.post(
        "/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert r.status_code == 200
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_reading_requires_active_borrow(client: TestClient, db: Session) -> None:
    email, book_id = _seed_user_and_book(db)
    headers = _login_headers(client, email, "readerpass123")

    # Denied before borrowing
    r = client.get(f"/api/v1/books/{book_id}/read", headers=headers)
    assert r.status_code == 403

    # Borrow book -> Reading Mode succeeds
    borrow_res = client.post(
        "/api/v1/borrow/",
        json={"book_id": book_id, "days_to_borrow": 7},
        headers=headers,
    )
    assert borrow_res.status_code == 200

    read_res = client.get(f"/api/v1/books/{book_id}/read", headers=headers)
    assert read_res.status_code == 200
    payload = read_res.json()
    assert payload["title"] == "The Cloud Chronicle"
    assert "Every resilient system" in payload["content"]
    assert payload["notification_status"] == "ok"


def test_due_notification_and_auto_revoke(client: TestClient, db: Session) -> None:
    email, book_id = _seed_user_and_book(db)
    headers = _login_headers(client, email, "readerpass123")

    borrow_res = client.post(
        "/api/v1/borrow/",
        json={"book_id": book_id, "days_to_borrow": 5},
        headers=headers,
    )
    record_id = UUID(borrow_res.json()["id"])

    # Move due_date to 1 day ago (overdue, within 3-day grace period)
    rec = db.query(BorrowRecord).filter(BorrowRecord.id == record_id).first()
    assert rec is not None
    rec.borrowed_at = datetime.now(timezone.utc) - timedelta(days=10)
    rec.due_date = datetime.now(timezone.utc) - timedelta(days=1)
    db.commit()

    notif_res = client.get("/api/v1/borrow/notifications", headers=headers)
    assert notif_res.status_code == 200
    assert len(notif_res.json()) == 1
    assert notif_res.json()[0]["notification_status"] == "overdue"

    # Still readable during grace period
    read_res = client.get(f"/api/v1/books/{book_id}/read", headers=headers)
    assert read_res.status_code == 200
    assert read_res.json()["notification_status"] == "overdue"

    # Move due_date to 4 days ago (past 3-day grace period -> auto-revoked)
    rec = db.query(BorrowRecord).filter(BorrowRecord.id == record_id).first()
    assert rec is not None
    rec.due_date = datetime.now(timezone.utc) - timedelta(days=4)
    db.commit()

    # Reading Mode now denied with revoked message
    revoked_read = client.get(f"/api/v1/books/{book_id}/read", headers=headers)
    assert revoked_read.status_code == 403
    assert "revoked" in revoked_read.json()["detail"].lower()

    # Record marked REVOKED and available_copies restored to 2
    history = client.get("/api/v1/borrow/me", headers=headers).json()
    assert history[0]["status"] == Status.REVOKED.value
    assert history[0]["notification_status"] == "revoked"

    book_res = client.get(f"/api/v1/books/{book_id}").json()
    assert book_res["available_copies"] == 2
