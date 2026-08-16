"""Celery scaffolding.

Configured in eager mode for the skeleton so the generation flow completes
synchronously without a separate worker. Wiring the real async generation
pipeline through Celery is a future iteration.
"""

from celery import Celery

from app.config import get_settings

_settings = get_settings()

celery_app = Celery(
    "suite_visual",
    broker=_settings.redis_url,
    backend=_settings.redis_url,
)
celery_app.conf.task_always_eager = _settings.celery_task_always_eager
celery_app.conf.task_eager_propagates = True


@celery_app.task(name="tasks.ping")
def ping() -> str:
    return "pong"
