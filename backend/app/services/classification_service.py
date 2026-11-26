"""AI waste image classification service using a pretrained Hugging Face ViT model."""

from dataclasses import dataclass
import logging
from pathlib import Path
from threading import Lock
from typing import Any

from PIL import Image
import torch
from transformers import (
    AutoImageProcessor,
    AutoModelForImageClassification,
    ViTImageProcessorPil,
)

from app.config import get_settings
from app.services.disposal_service import DisposalGuideInfo, get_disposal_guide
from app.utils.exceptions import ClassificationError, ModelUnavailableError

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ClassificationResult:
    """Structured output returned by waste image inference."""

    raw_label: str
    predicted_category: str
    confidence: float
    is_confident: bool
    confidence_message: str
    is_recyclable: bool
    disposal_instructions: str
    disposal_guide: DisposalGuideInfo | None = None


_MODEL_LOCK = Lock()
_MODEL_CACHE: dict[str, tuple[Any, Any]] = {}


def reset_model_cache() -> None:
    """Clear the cached classification model (primarily for automated tests)."""
    with _MODEL_LOCK:
        _MODEL_CACHE.clear()


def _load_processor(model_id: str, local_files_only: bool) -> Any:
    """Load the image processor, falling back to Pillow-based ViT processor if needed."""
    try:
        return AutoImageProcessor.from_pretrained(
            model_id, local_files_only=local_files_only
        )
    except ImportError:
        return ViTImageProcessorPil.from_pretrained(
            model_id, local_files_only=local_files_only
        )


def get_model_bundle(model_id: str | None = None) -> tuple[Any, Any]:
    """Lazily load and cache the Hugging Face image processor and classification model."""
    resolved_id = model_id or get_settings().waste_model_id

    with _MODEL_LOCK:
        cached = _MODEL_CACHE.get(resolved_id)
        if cached is not None:
            return cached

        for local_only in (True, False):
            try:
                processor = _load_processor(resolved_id, local_files_only=local_only)
                model = AutoModelForImageClassification.from_pretrained(
                    resolved_id, local_files_only=local_only
                )
                model.eval()
                _MODEL_CACHE[resolved_id] = (processor, model)
                logger.info(
                    "Loaded waste classification model '%s' (local_files_only=%s).",
                    resolved_id,
                    local_only,
                )
                return processor, model
            except OSError as exc:
                if local_only:
                    logger.info(
                        "Model '%s' not found in local cache; attempting Hugging Face download.",
                        resolved_id,
                    )
                    continue
                logger.exception("Failed to download or load model '%s'.", resolved_id)
                raise ModelUnavailableError(
                    f"Waste classification model '{resolved_id}' could not be loaded. "
                    "Ensure the model is cached locally or internet access to Hugging Face is available."
                ) from exc
            except Exception as exc:
                logger.exception("Unexpected error loading model '%s'.", resolved_id)
                raise ModelUnavailableError(
                    f"Waste classification model '{resolved_id}' is currently unavailable."
                ) from exc

    raise ModelUnavailableError(
        f"Waste classification model '{resolved_id}' could not be initialized."
    )


def classify_image(image_path: Path) -> ClassificationResult:
    """Run real waste classification inference on an image file."""
    settings = get_settings()
    processor, model = get_model_bundle(settings.waste_model_id)

    try:
        with Image.open(image_path) as img:
            rgb_image = img.convert("RGB")
            inputs = processor(images=rgb_image, return_tensors="pt")

        with torch.no_grad():
            outputs = model(**inputs)
            logits = outputs.logits[0]
            probabilities = torch.softmax(logits, dim=-1)
            top_prob, top_index = torch.max(probabilities, dim=0)
    except ModelUnavailableError:
        raise
    except Exception as exc:
        logger.exception("Inference failed for image '%s'.", image_path.name)
        raise ClassificationError(
            "Failed to run waste classification inference on the uploaded image."
        ) from exc

    confidence = round(float(top_prob.item()), 4)
    idx_int = int(top_index.item())
    id2label = getattr(model.config, "id2label", {})
    raw_label = str(id2label.get(idx_int, id2label.get(str(idx_int), "unknown")))

    threshold = settings.waste_confidence_threshold
    is_confident = confidence >= threshold
    guide = get_disposal_guide(
        raw_label,
        is_confident=is_confident,
        confidence=confidence,
    )

    if not is_confident:
        confidence_message = (
            f"Low confidence ({confidence:.1%}, below {threshold:.0%} threshold). "
            "The model cannot confidently identify this waste item."
        )
    else:
        confidence_message = (
            f"Identified as {guide.category_name} with {confidence:.1%} confidence."
        )

    return ClassificationResult(
        raw_label=raw_label,
        predicted_category=guide.category_name,
        confidence=confidence,
        is_confident=is_confident,
        confidence_message=confidence_message,
        is_recyclable=guide.is_recyclable,
        disposal_instructions=guide.disposal_instructions,
        disposal_guide=guide,
    )
