import json
import logging
from typing import Any, Dict, List, Optional
import httpx
from backend.app.config import settings

logger = logging.getLogger("gokboru.notifications.fcm")


class FCMNotificationService:
    """
    GÖKBÖRÜ Firebase Cloud Messaging (FCM) Mobil Push Bildirim Servisi
    Melih Başaran — İP 4.3 & 4.4
    """

    def __init__(self, server_key: Optional[str] = None):
        self.server_key = server_key or settings.FCM_SERVER_KEY
        self.enabled = bool(settings.FCM_ENABLED and self.server_key)
        self.fcm_url = "https://fcm.googleapis.com/fcm/send"

    async def send_violation_push(
        self,
        violation: Dict[str, Any],
        camera_name: str = "Güvenlik Kamerası",
        target_tokens: Optional[List[str]] = None,
        topic: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Mobil güvenlik ekiplerine zengin içerikli (Rich Push: başlık, mesaj, fotoğraf, derin bağlantı) bildirim gönderir.
        """
        topic = topic or settings.FCM_DEFAULT_TOPIC
        alert_id = violation.get("id", "N/A")
        ts = str(violation.get("timestamp", ""))
        snap_url = violation.get("snapshot_url", "")

        # Güvenlik personeli için anlık bildirim başlığı ve içeriği
        title = "⚠️ GÖKBÖRÜ: Sigara İhlali Algılandı!"
        body = f"{camera_name} noktasında aktif sigara/tütün kullanımı doğrulandı. ({ts})"

        payload_data = {
            "type": "VIOLATION_ALERT",
            "violation_id": alert_id,
            "camera_name": camera_name,
            "track_id": str(violation.get("track_id", 0)),
            "conf": str(violation.get("conf", 0.0)),
            "y_rel": str(violation.get("y_rel", 0.0)),
            "timestamp": ts,
            "snapshot_url": snap_url,
            "clip_url": str(violation.get("clip_url") or ""),
            "click_action": "FLUTTER_NOTIFICATION_CLICK"
        }

        if not self.enabled:
            logger.info(f"[SIMULASYON] FCM bildirimi simüle edildi (FCM_SERVER_KEY tanımsız). Hedef: {topic or target_tokens}")
            return {
                "ok": True,
                "simulated": True,
                "channel": "FCM",
                "message": f"FCM simülasyonu başarılı. Hedef: /topics/{topic}"
            }

        headers = {
            "Authorization": f"key={self.server_key}",
            "Content-Type": "application/json"
        }

        req_body: Dict[str, Any] = {
            "priority": "high",
            "notification": {
                "title": title,
                "body": body,
                "image": f"http://localhost:8000{snap_url}" if snap_url.startswith("/") else snap_url,
                "sound": "default",
                "badge": 1
            },
            "data": payload_data
        }

        if target_tokens and len(target_tokens) > 0:
            if len(target_tokens) == 1:
                req_body["to"] = target_tokens[0]
            else:
                req_body["registration_ids"] = target_tokens
        else:
            req_body["to"] = f"/topics/{topic}"

        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                resp = await client.post(self.fcm_url, headers=headers, json=req_body)
                resp_json = resp.json()
                if resp.status_code == 200 and resp_json.get("failure", 0) == 0:
                    logger.info(f"FCM bildirimi başarıyla gönderildi: {alert_id}")
                    return {"ok": True, "channel": "FCM", "response": resp_json}
                else:
                    logger.warning(f"FCM bildirimi kısmi hata: {resp.text}")
                    return {"ok": False, "channel": "FCM", "response": resp_json}
            except Exception as e:
                logger.error(f"FCM sunucu hatası: {e}")
                return {"ok": False, "channel": "FCM", "error": str(e)}


fcm_service = FCMNotificationService()
