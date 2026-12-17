import ssl

from celery import Celery

from .config import Config
from .logging_setup import setup_logging
from .models import init_db


def make_celery():
    app = Celery("socialninja", broker=Config.REDIS_URL or "memory://", include=["app.tasks"])
    app.conf.update(
        task_ignore_result=True,            # results live in the jobs table, not in Redis
        task_acks_late=True,                # a worker crash puts the task back on the queue
        task_reject_on_worker_lost=True,
        worker_prefetch_multiplier=1,       # AI calls are slow; don't hoard tasks
        task_time_limit=180,
        task_soft_time_limit=150,
        broker_connection_retry_on_startup=True,
        task_always_eager=Config.CELERY_EAGER,
        task_eager_propagates=False,
        timezone="UTC",
        beat_schedule={
            "release-due-posts": {"task": "app.tasks.release_due_posts", "schedule": 60.0},
            "clean-old-jobs": {"task": "app.tasks.clean_old_jobs", "schedule": 6 * 3600.0},
        },
    )
    # Heroku Redis uses rediss:// with a self-signed certificate.
    if Config.REDIS_URL.startswith("rediss://"):
        app.conf.broker_use_ssl = {"ssl_cert_reqs": ssl.CERT_NONE}
    return app


celery = make_celery()


@celery.on_after_configure.connect
def _init(**_):
    init_db(Config.DATABASE_URL)
    Config.load_secret()


from celery.signals import setup_logging as _celery_setup_logging  # noqa: E402


@_celery_setup_logging.connect
def _logs(**_):
    setup_logging("worker")
