# LibOps Reading Mode, Notifications & Cover Management Plan

- [x] **Step 1: Schema & Alembic Migration**
  - Added `Status.REVOKED` to `backend/app/models/enums.py`.
  - Added `Book.content` (`Text`, nullable) to `backend/app/models/books.py`.
  - Added Alembic migration `b2c8f4e19a10_add_book_content_and_revoked_status.py` (verified against PostgreSQL).

- [x] **Step 2: Backend Reading, Notifications & Auto-Revoke Logic**
  - Updated `schemas/book.py` and `schemas/borrow.py` with `content`, `BookReadResponse`, `days_remaining`, and `notification_status`.
  - Added `reconcile_overdue_borrows` (3-day grace period) and `get_active_borrow_for_book` in `crud/crud_borrow.py`.
  - Added `GET /api/v1/books/{book_id}/read` and `GET /api/v1/borrow/notifications`.

- [x] **Step 3: Backend Tests**
  - Added `backend/tests/api/test_reading.py` covering borrow-gated reading, due-soon/overdue notifications, and automatic revocation after grace period.

- [x] **Step 4: Frontend UI (Reading Mode, Notifications & Cover Upload)**
  - Added `frontend/src/pages/ReadBook.tsx`, `frontend/src/components/BorrowNotifications.tsx`, and `/books/:bookId/read` route.
  - Updated `Books.tsx`, `BorrowHistory.tsx`, `Dashboard.tsx`, and `AdminDashboard.tsx`.

- [x] **Step 5: Verification**
  - `scripts/quality.sh --skip-trivy`: Ruff passed, 6/6 Pytest passed, `oxlint` 0 errors, Vite build passed.
  - Docker Compose `backend` & `frontend` rebuilt cleanly and Alembic upgraded `a1aa643b2e00 -> b2c8f4e19a10` on PostgreSQL.
