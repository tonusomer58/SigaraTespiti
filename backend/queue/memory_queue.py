import asyncio
import logging
import threading
import time
from typing import Any, Dict, List, Optional
from backend.notifications.dispatcher import dispatcher
from backend.app.database import SessionLocal

logger = logging.getLogger("gokboru.queue.memory")


class InMemoryNotificationQueue:
    """
    Redis / Celery servisinin çalışmadığı yerel test veya geliştirme ortamlarında
    arka planda üstel geri çekilme (exponential retry) ile çalışan asenkron bellek içi kuyruk.
    """

    def __init__(self, max_retries: int = 4):
        self.max_retries = max_retries
        self._queue: asyncio.Queue = asyncio.Queue()
        self._worker_task: Optional[asyncio.Task] = None
        self._running = False

    async def enqueue(
        self,
        violation_dict: Dict[str, Any],
        channels: Optional[List[str]] = None,
        camera_name: str = "Güvenlik Kamerası",
        location: str = "Kapalı Alan"
    ):
        await self._queue.put((violation_dict, channels, camera_name, location, 0))

    async def start(self):
        self._running = True
        self._worker_task = asyncio.create_task(self._worker_loop())
        logger.info("Bellek içi bildirim kuyruğu (In-Memory Queue) başlatıldı.")

    async def stop(self):
        self._running = False
        if self._worker_task:
            self._worker_task.cancel()

    async def _worker_loop(self):
        while self._running:
            try:
                violation_dict, channels, camera_name, location, retry_count = await self._queue.get()
                db = SessionLocal()
                try:
                    res = await dispatcher.dispatch_violation(
                        violation=violation_dict,
                        channels=channels,
                        camera_name=camera_name,
                        location=location,
                        db=db
                    )
                    if not res.get("ok") and retry_count < self.max_retries:
                        backoff = (2 ** retry_count) * 2
                        logger.warning(
                            f"Kuyruk görevi #{violation_dict.get('id')} {backoff}s sonra tekrar denenecek (Deneme: {retry_count + 1})"
                        )
                        await asyncio.sleep(backoff)
                        await self._queue.put((violation_dict, channels, camera_name, location, retry_count + 1))
                finally:
                    db.close()
                    self._queue.task_done()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Kuyruk işleyici döngü hatası: {e}")
                await asyncio.sleep(1.0)


memory_queue = InMemoryNotificationQueue()
