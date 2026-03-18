"""Deal CRUD and search endpoints."""

import math
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, asc
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Deal
from app.schemas import DealOut, DealsListOut

router = APIRouter(prefix="/api/deals", tags=["deals"])


@router.get("", response_model=DealsListOut)
def list_deals(
    page: int = Query(1, ge=1),
    per_page: int = Query(25, ge=1, le=100),
    sort_by: str = Query("deal_date", enum=["deal_date", "deal_value", "ev_ebitda", "target", "buyer", "sector"]),
    sort_dir: str = Query("desc", enum=["asc", "desc"]),
    sector: str | None = None,
    geography: str | None = None,
    min_value: float | None = None,
    max_value: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    min_confidence: float = Query(0.0, ge=0.0, le=1.0),
    search: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Deal)

    # Apply filters
    if sector:
        query = query.filter(Deal.sector == sector)
    if geography:
        query = query.filter(Deal.geography == geography)
    if min_value is not None:
        query = query.filter(Deal.deal_value >= min_value)
    if max_value is not None:
        query = query.filter(Deal.deal_value <= max_value)
    if date_from:
        query = query.filter(Deal.deal_date >= date_from)
    if date_to:
        query = query.filter(Deal.deal_date <= date_to)
    if min_confidence > 0:
        query = query.filter(Deal.confidence_score >= min_confidence)
    if search:
        like_term = f"%{search}%"
        query = query.filter(
            Deal.headline.ilike(like_term)
            | Deal.buyer.ilike(like_term)
            | Deal.target.ilike(like_term)
            | Deal.seller.ilike(like_term)
        )

    total = query.count()

    # Sorting
    sort_col = getattr(Deal, sort_by, Deal.deal_date)
    order_fn = desc if sort_dir == "desc" else asc
    query = query.order_by(order_fn(sort_col))

    # Pagination
    offset = (page - 1) * per_page
    deals = query.offset(offset).limit(per_page).all()

    return DealsListOut(
        deals=[DealOut.model_validate(d) for d in deals],
        total=total,
        page=page,
        per_page=per_page,
        total_pages=math.ceil(total / per_page) if total > 0 else 1,
    )


@router.get("/{deal_id}", response_model=DealOut)
def get_deal(deal_id: int, db: Session = Depends(get_db)):
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Deal not found")
    return DealOut.model_validate(deal)
