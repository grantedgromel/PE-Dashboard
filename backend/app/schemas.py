from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class DealOut(BaseModel):
    id: int
    buyer: Optional[str] = None
    seller: Optional[str] = None
    target: Optional[str] = None
    deal_value: Optional[float] = None
    ev_ebitda: Optional[float] = None
    ev_revenue: Optional[float] = None
    sector: str
    geography: str
    deal_date: Optional[date] = None
    headline: Optional[str] = None
    source_url: Optional[str] = None
    confidence_score: Optional[float] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DealsListOut(BaseModel):
    deals: list[DealOut]
    total: int
    page: int
    per_page: int
    total_pages: int


class SummaryOut(BaseModel):
    total_deals: int
    total_value: Optional[float] = None
    avg_value: Optional[float] = None
    median_ev_ebitda: Optional[float] = None
    median_ev_revenue: Optional[float] = None


class SectorBreakdownItem(BaseModel):
    sector: str
    count: int
    avg_value: Optional[float] = None
    total_value: Optional[float] = None


class GeographyItem(BaseModel):
    geography: str
    count: int


class MonthlyItem(BaseModel):
    month: str
    count: int
    total_value: Optional[float] = None


class DealSizeBucket(BaseModel):
    bucket: str
    count: int
    min_val: float
    max_val: float


class MultiplesItem(BaseModel):
    id: int
    ev_ebitda: Optional[float] = None
    ev_revenue: Optional[float] = None
    deal_value: Optional[float] = None
    sector: str
    target: Optional[str] = None


class MultiplesTrendItem(BaseModel):
    month: str
    avg_ev_ebitda: Optional[float] = None
    avg_ev_revenue: Optional[float] = None
    count: int


class PipelineStatusOut(BaseModel):
    last_run: Optional[datetime] = None
    total_press_releases: int
    total_deals: int
    pending_processing: int
