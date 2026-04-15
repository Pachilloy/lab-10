import logging
import os
from datetime import datetime, timezone

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from .crud import delete_expired_books
from .database import SessionLocal

CLEANUP_INTERVAL_SECONDS = int(os.getenv("CLEANUP_INTERVAL_SECONDS", "30"))
BOOK_RETENTION_SECONDS = int(os.getenv("BOOK_RETENTION_SECONDS", "120"))
JOB_ID = "cleanup_old_books"

logger = logging.getLogger("library_scheduler")

scheduler = BackgroundScheduler()
scheduler_state = {
    "last_run": None,
    "last_deleted_count": 0,
}


def cleanup_old_books() -> int:
    with SessionLocal() as db:
        deleted_count = delete_expired_books(db, BOOK_RETENTION_SECONDS)
    scheduler_state["last_run"] = datetime.now(timezone.utc)
    scheduler_state["last_deleted_count"] = deleted_count
    logger.info(
        "Cleanup job finished: deleted=%s, retention_seconds=%s",
        deleted_count,
        BOOK_RETENTION_SECONDS,
    )
    return deleted_count


def start_scheduler() -> None:
    if scheduler.running:
        return
    scheduler.add_job(
        cleanup_old_books,
        trigger=IntervalTrigger(seconds=CLEANUP_INTERVAL_SECONDS),
        id=JOB_ID,
        replace_existing=True,
        max_instances=1,
    )
    scheduler.start()
    logger.info(
        "Scheduler started: interval=%s sec, retention=%s sec",
        CLEANUP_INTERVAL_SECONDS,
        BOOK_RETENTION_SECONDS,
    )


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped")


def get_scheduler_status() -> dict:
    job = scheduler.get_job(JOB_ID)
    return {
        "running": scheduler.running,
        "cleanup_interval_seconds": CLEANUP_INTERVAL_SECONDS,
        "retention_seconds": BOOK_RETENTION_SECONDS,
        "last_run": scheduler_state["last_run"],
        "last_deleted_count": scheduler_state["last_deleted_count"],
        "next_run": job.next_run_time if job else None,
    }
