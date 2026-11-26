"""Modular AI-powered EcoChat service supporting configurable LLM providers."""

from abc import ABC, abstractmethod
import logging

import httpx

from app.config import Settings, get_settings
from app.schemas.chat import ChatMessageRequest, ChatMessageResponse
from app.utils.exceptions import AIProviderTimeoutError, AIProviderUnavailableError

logger = logging.getLogger(__name__)

ECOCHAT_SYSTEM_PROMPT = """You are EcoChat, the helpful AI assistant for EcoVision AI ("See Waste. Sort Smart. Save Earth.").

Your role is to answer questions clearly and concisely in simple, everyday language suitable for students and ordinary users on these topics:
- Waste segregation and sorting
- Recycling practices and material preparation
- Composting and organic waste management
- Plastic pollution and waste reduction
- E-waste and battery safety/disposal
- Environmental sustainability and responsible disposal

Strict guidelines:
1. Keep answers practical, accurate, clear, and concise.
2. Do not invent unsupported scientific claims, unverified statistics, exact CO2 savings, or fixed recycling percentages.
3. Explicitly mention when local or municipal recycling rules may differ and encourage checking local guidelines when relevant.
4. For batteries and hazardous waste, always advise against placing them in household trash or curbside recycling, and never suggest opening, puncturing, or burning them.
5. If a user asks about topics unrelated to waste, recycling, environmental sustainability, or proper disposal (such as coding homework, entertainment, politics, medical advice, or unrelated trivia), politely decline and redirect the conversation back to environmental and waste-sorting topics."""

DEFAULT_MODELS: dict[str, str] = {
    "gemini": "gemini-2.5-flash",
    "mistral": "mistral-small-latest",
}


class BaseChatProvider(ABC):
    """Abstract interface for EcoChat LLM providers."""

    provider_name: str

    def __init__(self, api_key: str, model: str, timeout_seconds: float) -> None:
        self.api_key = api_key
        self.model = model
        self.timeout_seconds = timeout_seconds

    @abstractmethod
    async def complete(self, user_message: str) -> str:
        """Send a user message with the EcoChat system prompt and return the reply."""


class GeminiChatProvider(BaseChatProvider):
    """Google Gemini REST API adapter."""

    provider_name = "gemini"
    endpoint_template = (
        "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    )

    async def complete(self, user_message: str) -> str:
        url = self.endpoint_template.format(model=self.model)
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.api_key,
        }
        payload = {
            "system_instruction": {"parts": [{"text": ECOCHAT_SYSTEM_PROMPT}]},
            "contents": [{"role": "user", "parts": [{"text": user_message}]}],
            "generationConfig": {"temperature": 0.4, "maxOutputTokens": 600},
        }

        response = await _post_json(
            provider_name=self.provider_name,
            model=self.model,
            url=url,
            headers=headers,
            payload=payload,
            timeout_seconds=self.timeout_seconds,
        )

        try:
            candidates = response.get("candidates") or []
            parts = candidates[0]["content"]["parts"]
            text = "".join(part.get("text", "") for part in parts).strip()
        except (IndexError, KeyError, TypeError) as exc:
            logger.warning("Unexpected response structure from Gemini provider.")
            raise AIProviderUnavailableError(
                "AI chat provider returned an unreadable response."
            ) from exc

        if not text:
            raise AIProviderUnavailableError(
                "AI chat provider returned an empty response."
            )
        return text


class MistralChatProvider(BaseChatProvider):
    """Mistral AI Chat Completions REST API adapter."""

    provider_name = "mistral"
    endpoint = "https://api.mistral.ai/v1/chat/completions"

    async def complete(self, user_message: str) -> str:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": ECOCHAT_SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
            "temperature": 0.4,
            "max_tokens": 600,
        }

        response = await _post_json(
            provider_name=self.provider_name,
            model=self.model,
            url=self.endpoint,
            headers=headers,
            payload=payload,
            timeout_seconds=self.timeout_seconds,
        )

        try:
            choices = response.get("choices") or []
            text = str(choices[0]["message"]["content"]).strip()
        except (IndexError, KeyError, TypeError) as exc:
            logger.warning("Unexpected response structure from Mistral provider.")
            raise AIProviderUnavailableError(
                "AI chat provider returned an unreadable response."
            ) from exc

        if not text:
            raise AIProviderUnavailableError(
                "AI chat provider returned an empty response."
            )
        return text


CHAT_PROVIDERS: dict[str, type[BaseChatProvider]] = {
    "gemini": GeminiChatProvider,
    "mistral": MistralChatProvider,
}


async def _post_json(
    *,
    provider_name: str,
    model: str,
    url: str,
    headers: dict[str, str],
    payload: dict,
    timeout_seconds: float,
) -> dict:
    """Execute an async HTTP POST request without logging credentials or sensitive headers."""
    try:
        async with httpx.AsyncClient(timeout=timeout_seconds) as client:
            response = await client.post(url, headers=headers, json=payload)
    except httpx.TimeoutException as exc:
        logger.warning(
            "AI chat request timed out (provider=%s, model=%s, timeout=%ss).",
            provider_name,
            model,
            timeout_seconds,
        )
        raise AIProviderTimeoutError(
            "The EcoChat AI service timed out while generating a response. Please try again."
        ) from exc
    except httpx.RequestError as exc:
        logger.warning(
            "AI chat network error (provider=%s, model=%s, error=%s).",
            provider_name,
            model,
            type(exc).__name__,
        )
        raise AIProviderUnavailableError(
            "The EcoChat AI service is currently unreachable. Please try again later."
        ) from exc

    if response.status_code >= 400:
        logger.warning(
            "AI chat provider HTTP error (provider=%s, model=%s, status=%s).",
            provider_name,
            model,
            response.status_code,
        )
        raise AIProviderUnavailableError(
            f"The EcoChat AI service is currently unavailable (upstream status {response.status_code})."
        )

    try:
        return response.json()
    except ValueError as exc:
        logger.warning(
            "AI chat provider returned non-JSON payload (provider=%s, model=%s).",
            provider_name,
            model,
        )
        raise AIProviderUnavailableError(
            "The EcoChat AI service returned an invalid response format."
        ) from exc


def _resolve_api_key(settings: Settings, provider_name: str) -> str | None:
    """Resolve the API key for the selected provider without exposing secrets."""
    if settings.chat_llm_api_key:
        return settings.chat_llm_api_key
    if provider_name == "gemini":
        return settings.gemini_api_key
    if provider_name == "mistral":
        return settings.mistral_api_key
    return None


def get_chat_provider(settings: Settings | None = None) -> BaseChatProvider:
    """Instantiate the configured EcoChat provider."""
    cfg = settings or get_settings()
    provider_name = cfg.chat_provider.strip().lower()
    provider_cls = CHAT_PROVIDERS.get(provider_name)

    if provider_cls is None:
        supported = ", ".join(sorted(CHAT_PROVIDERS))
        raise AIProviderUnavailableError(
            f"Unsupported AI chat provider '{provider_name}'. Supported providers: {supported}."
        )

    api_key = _resolve_api_key(cfg, provider_name)
    if not api_key:
        raise AIProviderUnavailableError(
            f"EcoChat AI provider '{provider_name}' is not configured. "
            "Set CHAT_LLM_API_KEY (or provider-specific key) in the backend environment."
        )

    model = cfg.chat_model or DEFAULT_MODELS[provider_name]
    return provider_cls(
        api_key=api_key,
        model=model,
        timeout_seconds=cfg.chat_timeout_seconds,
    )


async def generate_chat_reply(payload: ChatMessageRequest) -> ChatMessageResponse:
    """Generate an environmental sustainability reply from the configured AI provider."""
    provider = get_chat_provider()
    reply_text = await provider.complete(payload.message)
    return ChatMessageResponse(
        reply=reply_text,
        model=provider.model,
        provider=provider.provider_name,
    )
