"""Image validation and local upload storage utilities using Pillow."""

from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile, status
from PIL import Image, UnidentifiedImageError

from app.config import get_settings
from app.utils.exceptions import InvalidFileError

ALLOWED_IMAGE_EXTENSIONS: frozenset[str] = frozenset(
    {".jpg", ".jpeg", ".png", ".webp"}
)
ALLOWED_IMAGE_FORMATS: frozenset[str] = frozenset({"JPEG", "PNG", "WEBP"})
FORMAT_TO_EXTENSION: dict[str, str] = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp",
}


def ensure_upload_dir() -> Path:
    """Create the configured upload directory if it does not exist."""
    settings = get_settings()
    upload_dir = settings.resolved_upload_dir
    upload_dir.mkdir(parents=True, exist_ok=True)
    return upload_dir


def sanitize_image_url(stored_path: str) -> str:
    """Convert a stored image reference to a safe public /uploads/<filename> URL."""
    filename = Path(stored_path).name
    return f"/uploads/{filename}"


async def validate_and_save_image(upload_file: UploadFile) -> tuple[Path, str]:
    """Validate an uploaded image via Pillow and save it safely inside uploads/.

    Returns:
        Tuple of (resolved local file path on disk, safe relative reference 'uploads/<name>').
    """
    settings = get_settings()
    raw_name = Path(upload_file.filename or "").name
    extension = Path(raw_name).suffix.lower()

    if extension not in ALLOWED_IMAGE_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_IMAGE_EXTENSIONS))
        raise InvalidFileError(
            f"Unsupported image extension '{extension or 'none'}'. Allowed: {allowed}.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error="unsupported_file_type",
        )

    if upload_file.content_type and not upload_file.content_type.startswith("image/"):
        raise InvalidFileError(
            f"Unsupported content type '{upload_file.content_type}'. Expected an image file.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error="unsupported_file_type",
        )

    max_bytes = settings.max_upload_size_bytes
    try:
        content = await upload_file.read(max_bytes + 1)
    finally:
        await upload_file.close()
    if not content:
        raise InvalidFileError("Uploaded image file is empty.")

    if len(content) > max_bytes:
        raise InvalidFileError(
            f"Image exceeds maximum allowed size of {settings.max_upload_size_mb} MB.",
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            error="file_too_large",
        )

    try:
        with Image.open(BytesIO(content)) as verified_image:
            verified_image.verify()
            image_format = (verified_image.format or "").upper()

        with Image.open(BytesIO(content)) as decoded_image:
            decoded_image.load()
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError) as exc:
        raise InvalidFileError(
            "Uploaded file is corrupted or not a valid image.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error="corrupted_image",
        ) from exc

    if image_format not in ALLOWED_IMAGE_FORMATS:
        raise InvalidFileError(
            f"Unsupported image format '{image_format}'. Allowed: JPEG, PNG, WEBP.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error="unsupported_file_type",
        )

    upload_dir = ensure_upload_dir().resolve()
    safe_ext = FORMAT_TO_EXTENSION.get(image_format, extension)
    unique_filename = f"{uuid4().hex}{safe_ext}"
    destination = (upload_dir / unique_filename).resolve()

    if not destination.is_relative_to(upload_dir):
        raise InvalidFileError("Invalid upload destination path.")

    destination.write_bytes(content)
    return destination, f"uploads/{unique_filename}"
