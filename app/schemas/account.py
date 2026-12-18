import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class AccountBase(BaseModel):
    """Common attributes shared between account creation and reading."""

    name: str = Field(..., min_length=1, max_length=100)
    currency: str = Field(
        default="USD", min_length=3, max_length=3, pattern=r"^[A-Z]{3}$"
    )


class AccountCreate(AccountBase):
    """Schema for creating a new account (POST /accounts)."""

    balance: Decimal = Field(default=Decimal("0.00"), max_digits=12, decimal_places=2)


class AccountUpdate(BaseModel):
    """Schema for partially updating an account (PATCH /accounts/{account_id})."""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    currency: str | None = Field(
        default=None, min_length=3, max_length=3, pattern=r"^[A-Z]{3}$"
    )


class AccountResponse(AccountBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    user_id: uuid.UUID
    balance: Decimal
    created_at: datetime
    updated_at: datetime
