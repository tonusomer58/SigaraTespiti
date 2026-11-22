import asyncio
import json
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional
from backend.queue.celery_app import celery_app
from backend.app.database import SessionLocal
from backend.app.models.notification_log import NotificationLog
from backend.notifications.dispatcher import dispatcher

logger = logging.getLogger("gokboru.queue.tasks")


@celery_app.task(
    bind=True,
    max_retries=5,
    default_retry_delay=5,
    retry_backoff=True,
    retry_backoff_max=120,
    retry_jitter=True,
    name="backend.queue.tasks.send_violation_notification"
)
def send_violation_notification(
    self,
    violation_dict: Dict[str, Any],
    channels: Optional[List[str]] = None,
    camera_name: str = "Güvenlik Kamerası",
    location: str = "Kapalı Alan"
):
    """
    Çok kanallı ihlal bildirimini asenkron olarak işler ve hata durumunda
    üstel geri çekilme (exponential backoff) ile yeniden dener.
    Melih Başaran — İP 4.5
    """
    v_id = violation_dict.get("id", "N/A")
    retry_num = self.request.retries
    logger.info(f"Celery Görevi Başlatıldı: İhlal #{v_id} (Deneme: {retry_num})")

    db = SessionLocal()
    try:
        # Asenkron dispatcher'ı senkron Celery iş parçacığında koştur
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            res = loop.run_until_complete(
                dispatcher.dispatch_violation(
                    violation=violation_dict,
                    channels=channels,
                    camera_name=camera_name,
                    location=location,
                    db=db
                )
            )
        finally:
            loop.close()

        if not res.get("ok"):
            # Başarısız kanallar varsa yeniden deneme (retry) tetikle
            raise RuntimeError(f"Bildirim kanallarında kısmi/tam hata: {res.get('results')}")

        logger.info(f"Celery Görevi Başarıyla Tamamlandı: #{v_id}")
        return res

    except Exception as exc:
        logger.warning(f"Görev hatası #{v_id}: {exc} - Yeniden deneniyor (Deneme #{retry_num + 1})...")

        # Veritabanında log durumunu RETRYING olarak güncelle
        try:
            logs = db.query(NotificationLog).filter(NotificationLog.violation_id == v_id).all()
            for log in logs:
                log.status = "RETRYING"
                log.retry_count = retry_num + 1
                log.error_message = str(exc)
            db.commit()
        except Exception:
            db.rollback()

        # Celery retry fırlat
        raise self.retry(exc=exc)
    finally:
        db.close()
