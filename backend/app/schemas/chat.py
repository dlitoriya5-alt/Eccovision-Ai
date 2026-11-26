"""Pydantic schemas for the eco-assistant chat endpoints."""

from pydantic import BaseModel, Field, field_validator


class ChatMessageRequest(BaseModel):
    """Request payload for sending a message to the EcoVision AI assistant."""

    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="User question about waste sorting, recycling, or sustainability (1-2000 characters).",
    )
    user_id: int | None = None

    @field_validator("message")
    @classmethod
    def validate_non_empty_message(cls, value: str) -> str:
        """Reject whitespace-only messages while preserving length limits."""
        stripped = value.strip()
        if not stripped:
            raise ValueError("Message cannot be empty or whitespace only.")
        return stripped


class ChatMessageResponse(BaseModel):
    """Response payload from the EcoVision AI assistant."""

    reply: str
    model: str | None = None
    provider: str | None = None
