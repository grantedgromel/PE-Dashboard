"""Pipeline control endpoints: manual trigger and status."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import RawPressRelease, Deal
from app.schemas import PipelineStatusOut
from app.services.scheduler import run_pipeline

router = APIRouter(prefix="/api/pipeline", tags=["pipeline"])


@router.post("/trigger")
def trigger_pipeline():
    """Manually trigger an RSS fetch + deal extraction cycle."""
    run_pipeline()
    return {"status": "ok", "message": "Pipeline run completed"}


@router.get("/status", response_model=PipelineStatusOut)
def pipeline_status(db: Session = Depends(get_db)):
    """Get pipeline status: counts and last fetch time."""
    total_pr = db.query(func.count(RawPressRelease.id)).scalar() or 0
    total_deals = db.query(func.count(Deal.id)).scalar() or 0
    pending = db.query(func.count(RawPressRelease.id)).filter_by(
        is_deal=True, is_processed=False
    ).scalar() or 0
    last_run = db.query(func.max(RawPressRelease.fetched_at)).scalar()

    return PipelineStatusOut(
        last_run=last_run,
        total_press_releases=total_pr,
        total_deals=total_deals,
        pending_processing=pending,
    )
