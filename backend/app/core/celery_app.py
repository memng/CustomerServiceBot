from __future__ import annotations

import os
from celery import Celery


def make_celery() -> Celery:
    broker = os.environ.get("REDIS_URL") or "memory://"
    backend = os.environ.get("CELERY_RESULT_BACKEND") or ("redis://" if broker.startswith("redis") else "cache+memory://")
    app = Celery(
        "chatbot",
        broker=broker,
        backend=backend,
        include=["app.tasks.vectorize"],
    )
    app.conf.update(
        task_serializer="json",
        result_serializer="json",
        accept_content=["json"],
        timezone="UTC",
        enable_utc=True,
        task_always_eager=bool(os.environ.get("TASK_ALWAYS_EAGER", "").lower() in {"1", "true", "yes"}),
    )
    return app


celery_app = make_celery()
