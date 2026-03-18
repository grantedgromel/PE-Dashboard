"""Analytics aggregation endpoints for dashboard charts."""

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, case
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Deal
from app.schemas import (
    SummaryOut, SectorBreakdownItem, GeographyItem,
    MonthlyItem, DealSizeBucket, MultiplesItem, MultiplesTrendItem,
)

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


def _apply_filters(query, sector, geography, min_value, max_value, date_from, date_to):
    """Apply common filters to a query."""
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
    return query


# Common filter parameters
def _filter_params(
    sector: str | None = None,
    geography: str | None = None,
    min_value: float | None = None,
    max_value: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
):
    return {
        "sector": sector,
        "geography": geography,
        "min_value": min_value,
        "max_value": max_value,
        "date_from": date_from,
        "date_to": date_to,
    }


@router.get("/summary", response_model=SummaryOut)
def get_summary(
    sector: str | None = None,
    geography: str | None = None,
    min_value: float | None = None,
    max_value: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Deal)
    query = _apply_filters(query, sector, geography, min_value, max_value, date_from, date_to)

    total = query.count()
    total_value = db.query(func.sum(Deal.deal_value)).filter(Deal.id.in_(
        query.with_entities(Deal.id)
    )).scalar()
    avg_value = db.query(func.avg(Deal.deal_value)).filter(
        Deal.id.in_(query.with_entities(Deal.id)),
        Deal.deal_value.isnot(None),
    ).scalar()

    # Median EV/EBITDA (approximation via sorted values)
    ebitda_values = sorted([
        d.ev_ebitda for d in query.filter(Deal.ev_ebitda.isnot(None)).all()
    ])
    median_ebitda = None
    if ebitda_values:
        mid = len(ebitda_values) // 2
        median_ebitda = (
            ebitda_values[mid]
            if len(ebitda_values) % 2 == 1
            else (ebitda_values[mid - 1] + ebitda_values[mid]) / 2
        )

    revenue_values = sorted([
        d.ev_revenue for d in query.filter(Deal.ev_revenue.isnot(None)).all()
    ])
    median_revenue = None
    if revenue_values:
        mid = len(revenue_values) // 2
        median_revenue = (
            revenue_values[mid]
            if len(revenue_values) % 2 == 1
            else (revenue_values[mid - 1] + revenue_values[mid]) / 2
        )

    return SummaryOut(
        total_deals=total,
        total_value=round(total_value, 1) if total_value else None,
        avg_value=round(avg_value, 1) if avg_value else None,
        median_ev_ebitda=round(median_ebitda, 1) if median_ebitda else None,
        median_ev_revenue=round(median_revenue, 1) if median_revenue else None,
    )


@router.get("/by-sector", response_model=list[SectorBreakdownItem])
def by_sector(
    sector: str | None = None,
    geography: str | None = None,
    min_value: float | None = None,
    max_value: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(
        Deal.sector,
        func.count(Deal.id).label("count"),
        func.avg(Deal.deal_value).label("avg_value"),
        func.sum(Deal.deal_value).label("total_value"),
    )
    query = _apply_filters(query, sector, geography, min_value, max_value, date_from, date_to)
    rows = query.group_by(Deal.sector).order_by(func.count(Deal.id).desc()).all()

    return [
        SectorBreakdownItem(
            sector=r.sector,
            count=r.count,
            avg_value=round(r.avg_value, 1) if r.avg_value else None,
            total_value=round(r.total_value, 1) if r.total_value else None,
        )
        for r in rows
    ]


@router.get("/by-geography", response_model=list[GeographyItem])
def by_geography(
    sector: str | None = None,
    geography: str | None = None,
    min_value: float | None = None,
    max_value: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(
        Deal.geography,
        func.count(Deal.id).label("count"),
    )
    query = _apply_filters(query, sector, geography, min_value, max_value, date_from, date_to)
    rows = query.group_by(Deal.geography).order_by(func.count(Deal.id).desc()).all()

    return [GeographyItem(geography=r.geography, count=r.count) for r in rows]


@router.get("/by-month", response_model=list[MonthlyItem])
def by_month(
    sector: str | None = None,
    geography: str | None = None,
    min_value: float | None = None,
    max_value: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(
        func.strftime("%Y-%m", Deal.deal_date).label("month"),
        func.count(Deal.id).label("count"),
        func.sum(Deal.deal_value).label("total_value"),
    ).filter(Deal.deal_date.isnot(None))
    query = _apply_filters(query, sector, geography, min_value, max_value, date_from, date_to)
    rows = query.group_by("month").order_by("month").all()

    return [
        MonthlyItem(
            month=r.month,
            count=r.count,
            total_value=round(r.total_value, 1) if r.total_value else None,
        )
        for r in rows
    ]


@router.get("/deal-size-distribution", response_model=list[DealSizeBucket])
def deal_size_distribution(
    sector: str | None = None,
    geography: str | None = None,
    min_value: float | None = None,
    max_value: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
):
    buckets = [
        ("$10M - $50M", 10, 50),
        ("$50M - $100M", 50, 100),
        ("$100M - $250M", 100, 250),
        ("$250M - $500M", 250, 500),
    ]
    result = []
    for label, low, high in buckets:
        query = db.query(func.count(Deal.id)).filter(
            Deal.deal_value >= low,
            Deal.deal_value < high,
        )
        query = _apply_filters(query, sector, geography, min_value, max_value, date_from, date_to)
        count = query.scalar() or 0
        result.append(DealSizeBucket(bucket=label, count=count, min_val=low, max_val=high))

    return result


@router.get("/multiples", response_model=list[MultiplesItem])
def multiples(
    sector: str | None = None,
    geography: str | None = None,
    min_value: float | None = None,
    max_value: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Deal).filter(
        (Deal.ev_ebitda.isnot(None)) | (Deal.ev_revenue.isnot(None))
    )
    query = _apply_filters(query, sector, geography, min_value, max_value, date_from, date_to)
    deals = query.all()

    return [
        MultiplesItem(
            id=d.id,
            ev_ebitda=d.ev_ebitda,
            ev_revenue=d.ev_revenue,
            deal_value=d.deal_value,
            sector=d.sector,
            target=d.target,
        )
        for d in deals
    ]


@router.get("/multiples-trend", response_model=list[MultiplesTrendItem])
def multiples_trend(
    sector: str | None = None,
    geography: str | None = None,
    min_value: float | None = None,
    max_value: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(
        func.strftime("%Y-%m", Deal.deal_date).label("month"),
        func.avg(Deal.ev_ebitda).label("avg_ev_ebitda"),
        func.avg(Deal.ev_revenue).label("avg_ev_revenue"),
        func.count(Deal.id).label("count"),
    ).filter(
        Deal.deal_date.isnot(None),
        (Deal.ev_ebitda.isnot(None)) | (Deal.ev_revenue.isnot(None)),
    )
    query = _apply_filters(query, sector, geography, min_value, max_value, date_from, date_to)
    rows = query.group_by("month").order_by("month").all()

    return [
        MultiplesTrendItem(
            month=r.month,
            avg_ev_ebitda=round(r.avg_ev_ebitda, 1) if r.avg_ev_ebitda else None,
            avg_ev_revenue=round(r.avg_ev_revenue, 1) if r.avg_ev_revenue else None,
            count=r.count,
        )
        for r in rows
    ]
