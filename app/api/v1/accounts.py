import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.account import Account
from app.models.user import User
from app.schemas.account import AccountCreate, AccountResponse, AccountUpdate
from app.services import account_service

router = APIRouter(prefix="/accounts", tags=["Accounts"])

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.post(
    "",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Could not validate credentials.",
        },
    },
)
def create_account(
    account_in: AccountCreate, db: DbSession, current_user: CurrentUser
) -> Account:
    return account_service.create_account(
        db, user_id=current_user.id, account_in=account_in
    )


@router.get(
    "",
    response_model=list[AccountResponse],
    responses={
        status.HTTP_401_UNAUTHORIZED: {"description": "Could not validate credentials."}
    },
)
def list_accounts(db: DbSession, current_user: CurrentUser) -> list[Account]:
    return account_service.get_accounts(db, user_id=current_user.id)


@router.get(
    "/{account_id}",
    response_model=AccountResponse,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Could not validate credentials.",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Account not found.",
        },
    },
)
def read_account(
    db: DbSession, account_id: uuid.UUID, current_user: CurrentUser
) -> Account:
    return account_service.get_account_by_id(
        db, user_id=current_user.id, account_id=account_id
    )


@router.patch(
    "/{account_id}",
    response_model=AccountResponse,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Could not validate credentials.",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Account not found.",
        },
    },
)
def update_account(
    db: DbSession,
    account_id: uuid.UUID,
    account_in: AccountUpdate,
    current_user: CurrentUser,
) -> Account:
    return account_service.update_account(
        db, user_id=current_user.id, account_id=account_id, account_in=account_in
    )


@router.delete(
    "/{account_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Could not validate credentials.",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Account not found.",
        },
    },
)
def delete_account(
    db: DbSession, account_id: uuid.UUID, current_user: CurrentUser
) -> None:
    account_service.delete_account(db, user_id=current_user.id, account_id=account_id)
