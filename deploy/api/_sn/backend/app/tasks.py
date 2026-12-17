"""Celery tasks (used when REDIS_URL is set): thin wrappers around jobs.py."""
from . import jobs
from .celery_app import celery


@celery.task(bind=True, name="app.tasks.run_ai_job", max_retries=jobs.MAX_RETRIES)
def run_ai_job(self, job_id):
    final = self.request.is_eager or self.request.retries >= jobs.MAX_RETRIES
    if jobs.process_job(job_id, final_attempt=final) == jobs.RETRY:
        raise self.retry(countdown=jobs.retry_delay(self.request.retries))


@celery.task(name="app.tasks.release_due_posts")
def release_due_posts():
    return jobs.release_due_posts()


@celery.task(name="app.tasks.clean_old_jobs")
def clean_old_jobs(days=14):
    return jobs.clean_old_jobs(days)
