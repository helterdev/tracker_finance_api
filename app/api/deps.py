import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.user import User
from app.schemas.token import TokenPayload

security_scheme = HTTPBearer()

# Module-level pre-instantiated dependencies
DB_DEPENDENCY = Depends(get_db)
TOKEN_DEPENDENCY = Depends(security_scheme)


def get_current_user(
    db: Session = DB_DEPENDENCY,
    credentials: HTTPAuthorizationCredentials = TOKEN_DEPENDENCY,
) -> User:
    """Validate the Bearer JWT and return the authenticated user."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(credentials.credentials)
        token_data = TokenPayload.model_validate(payload)
    except jwt.InvalidTokenError, ValidationError:
        raise credentials_exception

    user = db.get(User, token_data.sub)
    if not user:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user.",
        )

    return user
