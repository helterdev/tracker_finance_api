import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.account import Account
from app.schemas.account import AccountCreate, AccountUpdate


def create_account(
    db: Session, user_id: uuid.UUID, account_in: AccountCreate
) -> Account:
    """Create a new financial account owned by the authenticated user."""
    account = Account(
        user_id=user_id,
        name=account_in.name,
        currency=account_in.currency,
        balance=account_in.balance,
    )

    db.add(account)
    db.commit()
    db.refresh(account)
    return account


def get_accounts(db: Session, user_id: uuid.UUID) -> list[Account]:
    """Return all financial accounts belonging to the authenticated user."""
    stmt = (
        select(Account)
        .where(Account.user_id == user_id)
        .order_by(Account.created_at.desc())
    )

    return list(db.scalars(stmt).all())


def get_account_by_id(
    db: Session, user_id: uuid.UUID, account_id: uuid.UUID
) -> Account:
    """Fetch a single account ensuring it exists and belongs to the user."""
    stmt = select(Account).where(Account.id == account_id, Account.user_id == user_id)

    account = db.scalar(stmt)

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Account not found"
        )
    return account


def update_account(
    db: Session, user_id: uuid.UUID, account_id: uuid.UUID, account_in: AccountUpdate
) -> Account:

    account = get_account_by_id(db, user_id=user_id, account_id=account_id)

    update_data = account_in.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(account, field, value)

    db.commit()
    db.refresh(account)

    return account


def delete_account(db: Session, user_id: uuid.UUID, account_id: uuid.UUID) -> None:
    account = get_account_by_id(db, user_id=user_id, account_id=account_id)

    db.delete(account)
    db.commit()
