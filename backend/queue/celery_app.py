import os
from celery import Celery
from backend.app.config import settings

# Celery uygulaması oluşturma
celery_app = Celery(
    "gokboru_tasks",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["backend.queue.tasks"]
)

# Celery konfigürasyon ayarları
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Europe/Istanbul",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=60,
    worker_concurrency=4,
    worker_prefetch_multiplier=1,
    task_routes={
        "backend.queue.tasks.send_violation_notification": {"queue": "notifications"},
        "backend.queue.tasks.process_video_clip": {"queue": "video_processing"},
    }
)
