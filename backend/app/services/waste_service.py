"""Service layer coordinating waste image upload, AI classification, EcoPoints, and persistence."""

import logging

from fastapi import UploadFile
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.waste_analysis import WasteAnalysis
from app.schemas.waste import (
    DisposalGuide,
    WasteAnalyzeResponse,
    WasteHistoryItem,
    WasteHistoryResponse,
)
from app.services import classification_service, ecopoints_service
from app.services.disposal_service import get_disposal_guide
from app.utils.file_utils import sanitize_image_url, validate_and_save_image

logger = logging.getLogger(__name__)


async def analyze_waste_image(
    file: UploadFile, db: Session, user_id: int | None = None
) -> WasteAnalyzeResponse:
    """Validate and save an uploaded image, classify it, persist it, and award EcoPoints."""
    saved_path, safe_relative_path = await validate_and_save_image(file)

    try:
        result = await run_in_threadpool(classification_service.classify_image, saved_path)
        guide_info = result.disposal_guide or get_disposal_guide(
            result.raw_label,
            is_confident=result.is_confident,
            confidence=result.confidence,
        )

        user = ecopoints_service.resolve_user(db, user_id)

        record = WasteAnalysis(
            user_id=user.id,
            image_path=safe_relative_path,
            predicted_category=result.predicted_category,
            confidence=result.confidence,
            is_recyclable=result.is_recyclable,
            disposal_instructions=result.disposal_instructions,
        )
        db.add(record)
        db.flush()

        points_awarded, _ = ecopoints_service.award_points_for_waste_analysis(
            db,
            user=user,
            analysis_id=record.id,
            predicted_category=record.predicted_category,
        )

        db.commit()
        db.refresh(record)
        db.refresh(user)
    except SQLAlchemyError:
        db.rollback()
        saved_path.unlink(missing_ok=True)
        logger.exception("Database transaction failed during waste analysis.")
        raise
    except Exception:
        db.rollback()
        saved_path.unlink(missing_ok=True)
        raise

    disposal_guide = DisposalGuide(
        category_name=guide_info.category_name,
        recycling_status=guide_info.recycling_status,
        is_recyclable=guide_info.is_recyclable,
        disposal_instructions=guide_info.disposal_instructions,
        preparation_steps=list(guide_info.preparation_steps),
        environmental_impact=guide_info.environmental_impact,
        safety_warnings=list(guide_info.safety_warnings),
        suggested_bin=guide_info.suggested_bin,
    )

    return WasteAnalyzeResponse(
        analysis_id=record.id,
        predicted_category=record.predicted_category,
        raw_label=result.raw_label,
        confidence=record.confidence,
        is_confident=result.is_confident,
        confidence_message=result.confidence_message,
        is_recyclable=record.is_recyclable,
        disposal_instructions=record.disposal_instructions,
        disposal_guide=disposal_guide,
        image_url=sanitize_image_url(record.image_path),
        points_awarded=points_awarded,
        total_eco_points=user.eco_points,
        created_at=record.created_at,
    )


def list_waste_analyses(
    db: Session, limit: int = 20, offset: int = 0
) -> WasteHistoryResponse:
    """Return paginated waste analysis history ordered newest first."""
    threshold = get_settings().waste_confidence_threshold

    total = db.scalar(select(func.count()).select_from(WasteAnalysis)) or 0
    rows = db.scalars(
        select(WasteAnalysis)
        .order_by(WasteAnalysis.created_at.desc(), WasteAnalysis.id.desc())
        .offset(offset)
        .limit(limit)
    ).all()

    items = [
        WasteHistoryItem(
            analysis_id=row.id,
            predicted_category=row.predicted_category,
            confidence=row.confidence,
            is_confident=row.confidence >= threshold,
            is_recyclable=row.is_recyclable,
            disposal_instructions=row.disposal_instructions,
            image_url=sanitize_image_url(row.image_path),
            created_at=row.created_at,
        )
        for row in rows
    ]

    return WasteHistoryResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=items,
    )
