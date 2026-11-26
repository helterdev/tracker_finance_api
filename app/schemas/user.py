import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    """Common attributes shared between user creation and reading."""

    email: EmailStr

    full_name: str | None = Field(default=None, max_length=150)


class UserCreate(UserBase):
    """Schema for registering a new user (POST /auth/register)."""

    password: str = Field(..., min_length=8, max_length=128)


class UserLogin(BaseModel):
    """Schema for logging in with JSON credentials (POST /auth/login)."""

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class UserUpdate(BaseModel):
    """Schema for partially updating a user's profile (PATCH)."""

    email: EmailStr | None = None
    full_name: str | None = Field(default=None, max_length=150)
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserResponse(UserBase):
    """Safe HTTP output schema returned to the client."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime
