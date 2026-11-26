"""Router for the EcoChat AI environmental sustainability assistant."""

from fastapi import APIRouter

from app.schemas.chat import ChatMessageRequest, ChatMessageResponse
from app.schemas.common import ErrorResponse
from app.services import chat_service

router = APIRouter(prefix="/chat", tags=["EcoChat AI"])


@router.post(
    "",
    response_model=ChatMessageResponse,
    responses={
        422: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
        504: {"model": ErrorResponse},
    },
    summary="Ask EcoChat AI about waste sorting, recycling, or sustainability",
)
async def chat_with_assistant(payload: ChatMessageRequest) -> ChatMessageResponse:
    """Send a user message to EcoChat AI using the configured LLM provider."""
    return await chat_service.generate_chat_reply(payload)
