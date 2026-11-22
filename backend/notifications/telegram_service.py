import json
import logging
import os
from typing import Any, Dict, Optional
import httpx
from backend.app.config import settings

logger = logging.getLogger("gokboru.notifications.telegram")


class TelegramNotificationService:
    """
    GÖKBÖRÜ Telegram Bot Bildirim Servisi (Fotoğraf + Konum + Saat + Hızlı Aksiyon)
    Melih Başaran — İP 4.1 & 4.2
    """

    def __init__(self, bot_token: Optional[str] = None, chat_id: Optional[str] = None):
        self.bot_token = bot_token or settings.TELEGRAM_BOT_TOKEN
        self.chat_id = chat_id or settings.TELEGRAM_CHAT_ID
        self.enabled = bool(settings.TELEGRAM_ENABLED and self.bot_token and "Example" not in self.bot_token)
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"

    def build_violation_caption(self, violation: Dict[str, Any], camera_name: str = "Güvenlik Kamerası", location: str = "Kapalı Alan") -> str:
        """Kolluk ve güvenlik birimlerine uygun formatlanmış Türkçe bildirim metni."""
        ts = violation.get("timestamp") or "Bilinmiyor"
        tid = violation.get("track_id", 0)
        conf = float(violation.get("conf", 0.0)) * 100
        y_rel = float(violation.get("y_rel", 0.0))
        crowd = violation.get("crowd_person_count", 1)
        alert_id = violation.get("id", "N/A")

        caption = (
            f"🚨 <b>GÖKBÖRÜ — SİGARA / TÜTÜN İHLALİ</b> 🚨\n\n"
            f"📍 <b>Konum:</b> {location}\n"
            f"📹 <b>Kamera:</b> {camera_name}\n"
            f"⏰ <b>Zaman:</b> {ts}\n"
            f"👤 <b>Takip ID:</b> #{tid} (Kişi Sayısı: {crowd})\n"
            f"🎯 <b>YOLO Güveni:</b> %{conf:.1f}\n"
            f"📐 <b>Göreceli Y:</b> {y_rel:.2f} (Zemin üstü aktif kullanım)\n"
            f"🆔 <b>Alarm Kodu:</b> <code>{alert_id}</code>\n\n"
            f"⚠️ <i>10 ardışık kare doğrulaması ve FSM kararıyla onaylanmıştır.</i>"
        )
        return caption

    def build_inline_keyboard(self, alert_id: str) -> Dict[str, Any]:
        """Operatörün doğrudan Telegram üzerinden ihlali doğrulayabilmesi veya yanlış alarm işaretleyebilmesi için inline butonlar."""
        return {
            "inline_keyboard": [
                [
                    {"text": "✅ İhlali Doğrula (Müdahale)", "callback_data": f"flag:{alert_id}:CONFIRMED"},
                    {"text": "❌ Yanlış Alarm", "callback_data": f"flag:{alert_id}:FALSE_POSITIVE"}
                ],
                [
                    {"text": "📋 Web Paneli Aç", "url": f"http://localhost:8000"}
                ]
            ]
        }

    async def send_violation_alert(
        self,
        violation: Dict[str, Any],
        camera_name: str = "Güvenlik Kamerası",
        location: str = "Kapalı Alan"
    ) -> Dict[str, Any]:
        """
        İhlal anının fotoğrafını ve konum/saat metnini Telegram grubuna/kanalına gönderir.
        """
        if not self.enabled:
            logger.info(f"[SIMULASYON] Telegram bildirimi atlandı (Token tanımsız). İhlal: {violation.get('id')}")
            return {
                "ok": True,
                "simulated": True,
                "channel": "TELEGRAM",
                "message": "Telegram token tanımsız veya devre dışı, simülasyon modunda kaydedildi."
            }

        caption = self.build_violation_caption(violation, camera_name, location)
        reply_markup = self.build_inline_keyboard(violation.get("id", ""))
        snap_url = violation.get("snapshot_url", "")

        # Yerel dosya yolunu bul
        local_photo_path = None
        if snap_url:
            clean_rel = snap_url.lstrip("/")
            if clean_rel.startswith("media/alerts/"):
                clean_rel = clean_rel[len("media/alerts/"):]
            p = os.path.join(settings.ALERTS_IMG_DIR, clean_rel)
            if os.path.exists(p):
                local_photo_path = p

        async with httpx.AsyncClient(timeout=15.0) as client:
            try:
                if local_photo_path and os.path.exists(local_photo_path):
                    with open(local_photo_path, "rb") as photo_file:
                        files = {"photo": (os.path.basename(local_photo_path), photo_file, "image/jpeg")}
                        data = {
                            "chat_id": self.chat_id,
                            "caption": caption,
                            "parse_mode": "HTML",
                            "reply_markup": json.dumps(reply_markup)
                        }
                        resp = await client.post(f"{self.base_url}/sendPhoto", data=data, files=files)
                else:
                    # Fotoğraf yoksa metin olarak gönder
                    data = {
                        "chat_id": self.chat_id,
                        "text": caption,
                        "parse_mode": "HTML",
                        "reply_markup": json.dumps(reply_markup)
                    }
                    resp = await client.post(f"{self.base_url}/sendMessage", json=data)

                result_json = resp.json()
                if resp.status_code == 200 and result_json.get("ok"):
                    logger.info(f"Telegram bildirimi iletildi: {violation.get('id')}")
                    return {"ok": True, "channel": "TELEGRAM", "response": result_json}
                else:
                    logger.error(f"Telegram API hatası: {resp.status_code} - {resp.text}")
                    return {"ok": False, "channel": "TELEGRAM", "error": resp.text}

            except Exception as e:
                logger.error(f"Telegram bağlantı hatası: {e}")
                return {"ok": False, "channel": "TELEGRAM", "error": str(e)}


telegram_service = TelegramNotificationService()
