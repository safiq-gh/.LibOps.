import math
from pydantic import BaseModel, ConfigDict, Field, computed_field
from typing import Optional
from uuid import UUID
from datetime import datetime, timezone
from app.models.enums import Status
from app.schemas.book import BookResponse


def compute_borrow_notification(
    record_status: Status, due_date: datetime, now: Optional[datetime] = None
) -> tuple[int, str]:
    """Return (days_remaining, notification_status) for a borrow record."""
    current = now or datetime.now(timezone.utc)
    due_utc = due_date if due_date.tzinfo else due_date.replace(tzinfo=timezone.utc)
    delta_seconds = (due_utc - current).total_seconds()

    if delta_seconds >= 0:
        days_remaining = math.ceil(delta_seconds / 86400)
    else:
        days_remaining = math.floor(delta_seconds / 86400)

    if record_status == Status.RETURNED:
        return days_remaining, "returned"
    if record_status == Status.REVOKED:
        return days_remaining, "revoked"
    if delta_seconds < 0:
        return days_remaining, "overdue"
    if delta_seconds <= 2 * 86400:
        return days_remaining, "due_soon"
    return days_remaining, "ok"

class BorrowRecordBase(BaseModel):
    user_id: UUID
    book_id: UUID
    due_date: datetime

class BorrowRecordCreate(BaseModel):
    book_id: UUID
    days_to_borrow: int = Field(14, ge=1, le=90)

class BorrowRecordUpdate(BaseModel):
    status: Optional[Status] = None
    returned_at: Optional[datetime] = None


class BorrowRecordResponse(BorrowRecordBase):
    id: UUID
    borrowed_at: datetime
    returned_at: Optional[datetime] = None
    status: Status
    created_at: datetime
    updated_at: datetime
    book: BookResponse

    @computed_field
    @property
    def days_remaining(self) -> int:
        days, _ = compute_borrow_notification(self.status, self.due_date)
        return days

    @computed_field
    @property
    def notification_status(self) -> str:
        _, state = compute_borrow_notification(self.status, self.due_date)
        return state

    model_config = ConfigDict(from_attributes=True)
