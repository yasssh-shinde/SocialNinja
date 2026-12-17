"""Entry point for Celery:
    celery -A worker.celery worker --loglevel=INFO
    celery -A worker.celery beat --loglevel=INFO
"""
from app.celery_app import celery  # noqa: F401
from app import tasks  # noqa: F401  (registers the tasks)
