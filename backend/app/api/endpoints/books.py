from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app import crud
from app.api import deps
from app.models.enums import Status
from app.models.user import User
from app.schemas.book import BookCreate, BookReadResponse, BookResponse, BookUpdate
from app.schemas.borrow import compute_borrow_notification
from app.utils.storage import storage_service

router = APIRouter()
BOOK_NOT_FOUND = "Book not found"


@router.get("/", response_model=list[BookResponse])
def read_books(
    db: Annotated[Session, Depends(deps.get_db)],
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve books.
    """
    crud.borrow.reconcile_overdue_borrows(db)
    books = crud.book.get_multi(db, skip=skip, limit=limit)
    return books


@router.post(
    "/",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
    responses={400: {"description": "A book with this ISBN already exists"}},
)
def create_book(
    *,
    db: Annotated[Session, Depends(deps.get_db)],
    book_in: BookCreate,
    current_user: Annotated[User, Depends(deps.get_current_active_admin)],
) -> Any:
    """
    Create new book. (Admin only)
    """
    book = crud.book.get_by_isbn(db, isbn=book_in.isbn)
    if book:
        raise HTTPException(
            status_code=400,
            detail="A book with this ISBN already exists in the system.",
        )
    book = crud.book.create(db, obj_in=book_in)
    return book


@router.get(
    "/{book_id}",
    response_model=BookResponse,
    responses={404: {"description": BOOK_NOT_FOUND}},
)
def read_book_by_id(
    book_id: UUID,
    db: Annotated[Session, Depends(deps.get_db)],
) -> Any:
    """
    Get a specific book by id.
    """
    book = crud.book.get(db, id=book_id)
    if not book:
        raise HTTPException(status_code=404, detail=BOOK_NOT_FOUND)
    return book


@router.put(
    "/{book_id}",
    response_model=BookResponse,
    responses={
        400: {"description": "A book with this ISBN already exists"},
        404: {"description": BOOK_NOT_FOUND},
    },
)
def update_book(
    *,
    db: Annotated[Session, Depends(deps.get_db)],
    book_id: UUID,
    book_in: BookUpdate,
    current_user: Annotated[User, Depends(deps.get_current_active_admin)],
) -> Any:
    """
    Update a book. (Admin only)
    """
    book = crud.book.get(db, id=book_id)
    if not book:
        raise HTTPException(status_code=404, detail=BOOK_NOT_FOUND)
    
    if book_in.isbn and book_in.isbn != book.isbn:
        existing_book = crud.book.get_by_isbn(db, isbn=book_in.isbn)
        if existing_book:
            raise HTTPException(
                status_code=400,
                detail="A book with this ISBN already exists in the system.",
            )

    book = crud.book.update(db, db_obj=book, obj_in=book_in)
    return book


@router.delete(
    "/{book_id}",
    response_model=BookResponse,
    responses={404: {"description": BOOK_NOT_FOUND}},
)
def delete_book(
    *,
    db: Annotated[Session, Depends(deps.get_db)],
    book_id: UUID,
    current_user: Annotated[User, Depends(deps.get_current_active_admin)],
) -> Any:
    """
    Delete a book. (Admin only)
    """
    book = crud.book.get(db, id=book_id)
    if not book:
        raise HTTPException(status_code=404, detail=BOOK_NOT_FOUND)
    book = crud.book.remove(db, id=book_id)
    return book


@router.post(
    "/{book_id}/cover",
    response_model=BookResponse,
    responses={
        400: {"description": "Invalid file type or file too large"},
        404: {"description": BOOK_NOT_FOUND},
    },
)
async def upload_book_cover(
    book_id: UUID,
    file: Annotated[UploadFile, File(...)],
    db: Annotated[Session, Depends(deps.get_db)],
    current_user: Annotated[User, Depends(deps.get_current_active_admin)],
) -> Any:
    """
    Upload cover image for a book. (Admin only)
    """
    book = crud.book.get(db, id=book_id)
    if not book:
        raise HTTPException(status_code=404, detail=BOOK_NOT_FOUND)
        
    allowed_types = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Only JPEG, PNG, and WebP are allowed."
        )
        
    MAX_SIZE = 5 * 1024 * 1024 # 5 MB
    if file.size is not None and file.size > MAX_SIZE:
        raise HTTPException(
            status_code=400, 
            detail="File too large. Maximum size is 5MB."
        )
    
    
    cover_url = await storage_service.upload_cover(file, str(book_id))
    
    # Update book cover URL
    book = crud.book.update(db, db_obj=book, obj_in={"cover_image_url": cover_url})
    return book


@router.get(
    "/{book_id}/read",
    response_model=BookReadResponse,
    responses={
        403: {"description": "Book not borrowed or access revoked"},
        404: {"description": BOOK_NOT_FOUND},
    },
)
def read_book_content(
    book_id: UUID,
    db: Annotated[Session, Depends(deps.get_db)],
    current_user: Annotated[User, Depends(deps.get_current_active_user)],
) -> Any:
    """
    Open a borrowed book in Reading Mode. Access is denied if not borrowed or if auto-revoked.
    """
    book = crud.book.get(db, id=book_id)
    if not book:
        raise HTTPException(status_code=404, detail=BOOK_NOT_FOUND)

    record = crud.borrow.get_active_borrow_for_book(
        db, user_id=current_user.id, book_id=book_id
    )
    if not record:
        latest = crud.borrow.get_latest_borrow_for_book(
            db, user_id=current_user.id, book_id=book_id
        )
        if latest and latest.status == Status.REVOKED:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access to this book was automatically revoked after the return grace period expired.",
            )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must borrow this book before opening Reading Mode.",
        )

    days_remaining, notification_status = compute_borrow_notification(
        record.status, record.due_date
    )
    return BookReadResponse(
        id=book.id,
        title=book.title,
        author=book.author,
        cover_image_url=book.cover_image_url,
        content=book.content,
        record_id=record.id,
        due_date=record.due_date,
        days_remaining=days_remaining,
        notification_status=notification_status,
        grace_period_days=crud.borrow.REVOKE_GRACE_DAYS,
    )

