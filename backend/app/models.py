from datetime import datetime, date

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Date, Text,
    ForeignKey, Index,
)

from app.database import Base


class RawPressRelease(Base):
    __tablename__ = "raw_press_releases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    guid = Column(String, unique=True, nullable=False, index=True)
    title = Column(Text, nullable=False)
    summary = Column(Text)
    link = Column(Text)
    published_at = Column(DateTime)
    fetched_at = Column(DateTime, default=datetime.utcnow)
    is_deal = Column(Boolean, default=False)
    is_processed = Column(Boolean, default=False)


class Deal(Base):
    __tablename__ = "deals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    press_release_id = Column(Integer, ForeignKey("raw_press_releases.id"), nullable=True)
    buyer = Column(String)
    seller = Column(String)
    target = Column(String)
    deal_value = Column(Float, nullable=True)  # USD millions
    ev_ebitda = Column(Float, nullable=True)
    ev_revenue = Column(Float, nullable=True)
    sector = Column(String, default="Other")
    geography = Column(String, default="Not Specified")
    deal_date = Column(Date, default=date.today)
    headline = Column(Text)
    source_url = Column(Text)
    confidence_score = Column(Float, default=0.5)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("ix_deals_sector", "sector"),
        Index("ix_deals_geography", "geography"),
        Index("ix_deals_deal_date", "deal_date"),
        Index("ix_deals_deal_value", "deal_value"),
    )
