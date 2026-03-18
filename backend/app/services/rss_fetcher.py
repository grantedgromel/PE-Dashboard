"""Fetch and filter BusinessWire RSS feeds for PE/M&A press releases."""

import logging
from datetime import datetime

import feedparser
from sqlalchemy.orm import Session

from app.config import RSS_FEED_URLS, DEAL_KEYWORDS
from app.models import RawPressRelease
from app.utils.text_cleaning import strip_html

logger = logging.getLogger(__name__)


def is_potential_deal(title: str, summary: str) -> bool:
    """Check if a press release is likely a PE/M&A deal based on keywords."""
    text = f"{title} {summary}".lower()
    return any(kw in text for kw in DEAL_KEYWORDS)


def fetch_feeds(db: Session) -> int:
    """Poll all configured RSS feeds and store new entries.

    Returns the number of new entries added.
    """
    new_count = 0

    for feed_url in RSS_FEED_URLS:
        try:
            feed = feedparser.parse(feed_url)
            if feed.bozo and not feed.entries:
                logger.warning("Feed parse error for %s: %s", feed_url, feed.bozo_exception)
                continue

            for entry in feed.entries:
                guid = entry.get("id") or entry.get("link", "")
                if not guid:
                    continue

                exists = db.query(RawPressRelease.id).filter_by(guid=guid).first()
                if exists:
                    continue

                title = entry.get("title", "")
                summary = strip_html(entry.get("summary", ""))
                link = entry.get("link", "")

                published = None
                if hasattr(entry, "published_parsed") and entry.published_parsed:
                    try:
                        published = datetime(*entry.published_parsed[:6])
                    except (TypeError, ValueError):
                        pass

                is_deal = is_potential_deal(title, summary)

                pr = RawPressRelease(
                    guid=guid,
                    title=title,
                    summary=summary,
                    link=link,
                    published_at=published,
                    fetched_at=datetime.utcnow(),
                    is_deal=is_deal,
                    is_processed=False,
                )
                db.add(pr)
                new_count += 1

            db.commit()

        except Exception as e:
            logger.error("Error fetching feed %s: %s", feed_url, e)
            db.rollback()

    logger.info("Fetched %d new press releases", new_count)
    return new_count
