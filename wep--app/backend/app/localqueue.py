"""Built-in background queue for zero-setup runs (no Redis, no Celery worker).

AI jobs run on a small thread pool inside the server, with the same retries as Celery.
A scheduler thread does what Celery beat does: releases due posts, cleans old jobs, backs up the database.
Run the server as ONE process in this mode (run.py does).
"""
import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from . import jobs
from .config import Config
from .models import Job, SessionFactory, backup_sqlite

log = logging.getLogger("worker.local")
_pool = ThreadPoolExecutor(max_workers=3, thread_name_prefix="ai-job")
_started = threading.Event()


def _run(job_id):
    for attempt in range(jobs.MAX_RETRIES + 1):
        if jobs.process_job(job_id, final_attempt=attempt == jobs.MAX_RETRIES) != jobs.RETRY:
            return
        time.sleep(jobs.retry_delay(attempt))


def submit(job_id):
    _pool.submit(_run, job_id)


def _resume_unfinished():
    """Jobs that were queued or running when the server stopped are picked up again."""
    with SessionFactory() as s:
        ids = [j.id for j in s.query(Job).filter(Job.status.in_(("queued", "running")))]
        for j in s.query(Job).filter(Job.status == "running"):
            j.status = "queued"
        s.commit()
    for i in ids:
        submit(i)
    if ids:
        log.info("Resumed %d unfinished AI jobs", len(ids))


def _scheduler():
    last_clean = last_backup = 0.0
    while True:
        try:
            jobs.release_due_posts()
            now = time.time()
            if now - last_clean > 6 * 3600:
                jobs.clean_old_jobs()
                last_clean = now
            if now - last_backup > 3600:          # checks hourly, copies once a day
                backup_sqlite(Config.DATABASE_URL, Config.BACKUP_DAYS)
                last_backup = now
        except Exception:
            log.exception("Scheduler run failed")
        time.sleep(60)


def start():
    if _started.is_set():
        return
    _started.set()
    _resume_unfinished()
    threading.Thread(target=_scheduler, name="scheduler", daemon=True).start()
    log.info("Built-in job queue and scheduler started")
