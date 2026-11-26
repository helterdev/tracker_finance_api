from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.security import create_access_token
from app.models.user import User
from app.schemas.token import Token
from app.schemas.user import UserCreate, UserLogin, UserResponse
from app.services.auth_service import authenticate_user, register_user

# Group all routes under the /auth prefix and the "Auth" tag in OpenAPI docs
router = APIRouter(prefix="/auth", tags=["Auth"])

# Reusable type aliases for dependency injection
DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "description": "The email address is already registered.",
        },
    },
)
def register(user_in: UserCreate, db: DbSession) -> User:
    """Register a new user and return their public profile (without password)."""
    return register_user(db, user_in)


@router.post(
    "/login",
    response_model=Token,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Incorrect credentials.",
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "Inactive user.",
        },
    },
)
def login(
    login_in: UserLogin,
    db: DbSession,
) -> Token:
    """Validate JSON credentials and return a Bearer JWT."""
    user = authenticate_user(db, email=login_in.email, password=login_in.password)
    access_token = create_access_token(subject=user.id)
    return Token(access_token=access_token)


@router.get(
    "/me",
    response_model=UserResponse,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Could not validate credentials.",
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "Inactive user.",
        },
    },
)
def read_current_user(current_user: CurrentUser) -> User:
    """Return the authenticated user's profile from their JWT token."""
    return current_user
