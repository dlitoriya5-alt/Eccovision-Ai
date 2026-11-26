"""Pydantic schemas for User resources."""

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import UTCDatetime


class UserBase(BaseModel):
    """Shared fields for User schemas."""

    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., min_length=3, max_length=255)
    full_name: str | None = Field(default=None, max_length=120)


class UserCreate(UserBase):
    """Schema for creating a user record."""


class UserResponse(UserBase):
    """Schema returned for a user record."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    eco_points: int
    is_active: bool
    created_at: UTCDatetime
