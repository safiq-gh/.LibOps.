from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import crud
from app.api import deps
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserUpdate

router = APIRouter()


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses={400: {"description": "User with this email already exists"}},
)
def create_user(
    *,
    db: Annotated[Session, Depends(deps.get_db)],
    user_in: UserCreate,
) -> Any:
    """
    Create new user. (Open endpoint for registration)
    """
    user = crud.user.get_by_email(db, email=user_in.email)
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this username already exists in the system.",
        )
    user_in.role = UserRole.MEMBER
    user_in.is_active = True
    user = crud.user.create(db, obj_in=user_in)
    return user


@router.get("/me", response_model=UserResponse)
def read_user_me(
    current_user: Annotated[User, Depends(deps.get_current_active_user)],
) -> Any:
    """
    Get current user.
    """
    return current_user


@router.put("/me", response_model=UserResponse)
def update_user_me(
    *,
    db: Annotated[Session, Depends(deps.get_db)],
    user_in: UserUpdate,
    current_user: Annotated[User, Depends(deps.get_current_active_user)],
) -> Any:
    """
    Update own user. Non-admin users cannot change their role or active status.
    """
    # Build update dict excluding fields that regular users should not change
    update_data = user_in.model_dump(exclude_unset=True, exclude={"role", "is_active"})
    user = crud.user.update(db, db_obj=current_user, obj_in=update_data)
    return user


@router.get("/", response_model=list[UserResponse])
def read_users(
    db: Annotated[Session, Depends(deps.get_db)],
    current_user: Annotated[User, Depends(deps.get_current_active_admin)],
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve users. (Admin only)
    """
    users = crud.user.get_multi(db, skip=skip, limit=limit)
    return users


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    responses={404: {"description": "User not found"}},
)
def read_user_by_id(
    user_id: UUID,
    current_user: Annotated[User, Depends(deps.get_current_active_admin)],
    db: Annotated[Session, Depends(deps.get_db)],
) -> Any:
    """
    Get a specific user by id. (Admin only)
    """
    user = crud.user.get(db, id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
