"""Background scheduler for periodic RSS feed polling."""

import logging
from apscheduler.schedulers.background import BackgroundScheduler

from app.config import POLL_INTERVAL_MINUTES
from app.database import SessionLocal
from app.services.rss_fetcher import fetch_feeds
from app.services.deal_extractor import process_press_releases

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


def run_pipeline():
    """Execute one full RSS fetch + deal extraction cycle."""
    db = SessionLocal()
    try:
        new_entries = fetch_feeds(db)
        new_deals = process_press_releases(db)
        logger.info("Pipeline run complete: %d new entries, %d new deals", new_entries, new_deals)
    except Exception as e:
        logger.error("Pipeline run failed: %s", e)
    finally:
        db.close()


def start_scheduler():
    """Start the background scheduler with periodic RSS polling."""
    scheduler.add_job(
        run_pipeline,
        "interval",
        minutes=POLL_INTERVAL_MINUTES,
        id="rss_poll",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started. Polling every %d minutes.", POLL_INTERVAL_MINUTES)

    # Run one immediate poll on startup
    run_pipeline()


def stop_scheduler():
    """Shutdown the scheduler."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
