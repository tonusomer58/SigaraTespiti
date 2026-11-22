import json
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from backend.app.models.notification_log import NotificationLog
from backend.notifications.telegram_service import telegram_service
from backend.notifications.fcm_service import fcm_service

logger = logging.getLogger("gokboru.notifications.dispatcher")


class NotificationDispatcher:
    """
    Tüm bildirim kanallarını orkestre eden ve PostgreSQL `bildirim_loglari`
    tablosuna durum kaydeden merkezi servis.
    Melih Başaran — İP 4.1 - 4.5
    """

    @staticmethod
    async def dispatch_violation(
        violation: Dict[str, Any],
        channels: Optional[List[str]] = None,
        camera_name: str = "Güvenlik Kamerası",
        location: str = "Kapalı Alan",
        db: Optional[Session] = None
    ) -> Dict[str, Any]:
        if channels is None:
            channels = ["telegram", "fcm"]

        v_id = violation.get("id", "N/A")
        results = {}

        # 1. Telegram
        if "telegram" in channels:
            try:
                tg_res = await telegram_service.send_violation_alert(
                    violation=violation,
                    camera_name=camera_name,
                    location=location
                )
                results["telegram"] = tg_res
                if db:
                    log_entry = NotificationLog(
                        violation_id=v_id,
                        channel="TELEGRAM",
                        status="SENT" if tg_res.get("ok") else "FAILED",
                        recipient=telegram_service.chat_id or "default_chat",
                        message_payload=json.dumps(tg_res, ensure_ascii=False),
                        error_message=tg_res.get("error"),
                        sent_at=datetime.utcnow() if tg_res.get("ok") else None
                    )
                    db.add(log_entry)
            except Exception as e:
                logger.error(f"Telegram dağıtım hatası: {e}")
                results["telegram"] = {"ok": False, "error": str(e)}

        # 2. Firebase Cloud Messaging (FCM)
        if "fcm" in channels:
            try:
                fcm_res = await fcm_service.send_violation_push(
                    violation=violation,
                    camera_name=camera_name
                )
                results["fcm"] = fcm_res
                if db:
                    log_entry = NotificationLog(
                        violation_id=v_id,
                        channel="FCM",
                        status="SENT" if fcm_res.get("ok") else "FAILED",
                        recipient="topic/gokboru_security_team",
                        message_payload=json.dumps(fcm_res, ensure_ascii=False),
                        error_message=fcm_res.get("error"),
                        sent_at=datetime.utcnow() if fcm_res.get("ok") else None
                    )
                    db.add(log_entry)
            except Exception as e:
                logger.error(f"FCM dağıtım hatası: {e}")
                results["fcm"] = {"ok": False, "error": str(e)}

        if db:
            try:
                db.commit()
            except Exception as e:
                logger.error(f"Bildirim günlüğü kaydedilemedi: {e}")
                db.rollback()

        return {
            "ok": all(r.get("ok", False) for r in results.values()),
            "violation_id": v_id,
            "dispatched_channels": channels,
            "results": results
        }


dispatcher = NotificationDispatcher()
