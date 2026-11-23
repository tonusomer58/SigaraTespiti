import asyncio
import json
import logging
import os
from typing import Any, Callable, Dict, Optional
import httpx
from backend.app.config import settings

logger = logging.getLogger("gokboru.notifications.telegram")


class TelegramNotificationService:
    """
    GÖKBÖRÜ Telegram Bot Bildirim ve Etkileşimli Dinleyici Servisi
    Melih Başaran — İP 4.1 & 4.2
    """

    def __init__(self, bot_token: Optional[str] = None, chat_id: Optional[str] = None):
        self.bot_token = bot_token or settings.TELEGRAM_BOT_TOKEN
        self.chat_id = chat_id or settings.TELEGRAM_CHAT_ID
        self.enabled = bool(settings.TELEGRAM_ENABLED and self.bot_token and "Example" not in self.bot_token)
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"
        self._poll_task: Optional[asyncio.Task] = None
        self._polling: bool = False
        self._last_update_id: int = 0
        self._on_flag_callback: Optional[Callable[[str, str], Any]] = None
        self._status_provider: Optional[Callable[[], Dict[str, Any]]] = None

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
        rows = [
            [
                {"text": "✅ İhlali Doğrula (Müdahale)", "callback_data": f"flag:{alert_id}:DISPATCHED"},
                {"text": "❌ Yanlış Alarm", "callback_data": f"flag:{alert_id}:FALSE_POSITIVE"}
            ]
        ]
        # Telegram Bot API, localhost/127.0.0.1 URL butonlarını reddeder; yalnızca herkese açık URL tanımlıysa ekle
        panel_url = os.environ.get("PANEL_PUBLIC_URL", "").strip()
        if panel_url.startswith(("http://", "https://")) and "localhost" not in panel_url and "127.0.0.1" not in panel_url:
            rows.append([{"text": "📋 Web Paneli Aç", "url": panel_url}])
        return {"inline_keyboard": rows}

    async def send_violation_alert(
        self,
        violation: Dict[str, Any],
        camera_name: str = "Güvenlik Kamerası",
        location: str = "Kapalı Alan"
    ) -> Dict[str, Any]:
        """
        İhlal anının fotoğrafını ve bilgilerini Telegram sohbetine/grubuna gönderir.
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

        async with httpx.AsyncClient(timeout=15.0, trust_env=False) as client:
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

    async def start_polling(
        self,
        on_flag_callback: Optional[Callable[[str, str], Any]] = None,
        status_provider: Optional[Callable[[], Dict[str, Any]]] = None,
    ):
        """
        Telegram buton tıklamalarını (✅ İhlali Doğrula / ❌ Yanlış Alarm) ve /durum komutunu
        dinleyen arka plan long-polling döngüsünü başlatır.
        """
        if not self.enabled:
            logger.info("Telegram polling başlatılmadı (Bot token devre dışı).")
            return
        if self._poll_task is not None and not self._poll_task.done():
            return
        self._on_flag_callback = on_flag_callback
        self._status_provider = status_provider
        self._polling = True
        self._poll_task = asyncio.create_task(self._poll_loop())
        logger.info("Telegram etkileşimli buton dinleyicisi (long-polling) başlatıldı.")

    async def stop_polling(self):
        self._polling = False
        if self._poll_task is not None:
            self._poll_task.cancel()
            try:
                await self._poll_task
            except (asyncio.CancelledError, Exception):
                pass
            self._poll_task = None

    async def _poll_loop(self):
        # Başlangıçta eski bekleyen güncellemelerin offset'ini al (eski butonları tekrar işleme)
        async with httpx.AsyncClient(timeout=30.0, trust_env=False) as client:
            try:
                init_resp = await client.get(
                    f"{self.base_url}/getUpdates",
                    params={"timeout": 0, "limit": 100},
                )
                if init_resp.status_code == 200:
                    init_data = init_resp.json()
                    updates = init_data.get("result") or []
                    if updates:
                        self._last_update_id = updates[-1]["update_id"]
            except Exception as exc:
                logger.debug("Telegram başlangıç offset okunamadı: %s", exc)

            while self._polling:
                try:
                    params = {
                        "timeout": 20,
                        "offset": self._last_update_id + 1,
                        "allowed_updates": json.dumps(["callback_query", "message"]),
                    }
                    resp = await client.get(f"{self.base_url}/getUpdates", params=params)
                    if resp.status_code != 200:
                        await asyncio.sleep(3.0)
                        continue
                    data = resp.json()
                    if not data.get("ok"):
                        await asyncio.sleep(3.0)
                        continue

                    for upd in data.get("result") or []:
                        self._last_update_id = max(self._last_update_id, int(upd.get("update_id", 0)))
                        if "callback_query" in upd:
                            await self._handle_callback_query(client, upd["callback_query"])
                        elif "message" in upd:
                            await self._handle_message(client, upd["message"])
                except asyncio.CancelledError:
                    break
                except Exception as exc:
                    logger.debug("Telegram polling yenileniyor: %s", exc)
                    await asyncio.sleep(3.0)

    async def _handle_callback_query(self, client: httpx.AsyncClient, cb: Dict[str, Any]):
        cb_id = cb.get("id", "")
        cb_data = cb.get("data", "")
        msg = cb.get("message") or {}
        chat_id = (msg.get("chat") or {}).get("id")
        message_id = msg.get("message_id")
        user_info = cb.get("from") or {}
        actor = user_info.get("first_name") or user_info.get("username") or "Operatör"

        if not cb_data.startswith("flag:"):
            await client.post(f"{self.base_url}/answerCallbackQuery", json={"callback_query_id": cb_id})
            return

        parts = cb_data.split(":", 2)
        if len(parts) != 3:
            return
        _, alert_id, raw_status = parts
        status_val = "DISPATCHED" if raw_status in ("CONFIRMED", "DISPATCHED") else "FALSE_POSITIVE"

        updated = False
        try:
            if self._on_flag_callback is not None:
                res = self._on_flag_callback(alert_id, status_val)
                if asyncio.iscoroutine(res):
                    res = await res
                updated = bool(res)
            else:
                from backend.app.database import SessionLocal
                from backend.app.models import Violation
                with SessionLocal() as db:
                    db_v = db.query(Violation).filter(Violation.id == alert_id).first()
                    if db_v:
                        db_v.status = status_val
                        db.commit()
                        updated = True
        except Exception as exc:
            logger.error("Telegram buton durumu güncellenemedi: %s", exc)

        if status_val == "DISPATCHED":
            toast = "✅ İhlal doğrulandı (Müdahale onaylandı)"
            badge_text = f"✅ ONAYLANDI — {actor}"
        else:
            toast = "❌ Yanlış alarm olarak işaretlendi"
            badge_text = f"❌ YANLIŞ ALARM — {actor}"

        if not updated:
            toast += " (Test / Arşiv kaydı)"

        try:
            await client.post(
                f"{self.base_url}/answerCallbackQuery",
                json={"callback_query_id": cb_id, "text": toast, "show_alert": False},
            )
            if chat_id and message_id:
                await client.post(
                    f"{self.base_url}/editMessageReplyMarkup",
                    json={
                        "chat_id": chat_id,
                        "message_id": message_id,
                        "reply_markup": {
                            "inline_keyboard": [[{"text": badge_text, "callback_data": "noop"}]]
                        },
                    },
                )
        except Exception as exc:
            logger.debug("Telegram buton yanıtı gönderilemedi: %s", exc)

    async def _handle_message(self, client: httpx.AsyncClient, message: Dict[str, Any]):
        text = (message.get("text") or "").strip()
        chat_id = (message.get("chat") or {}).get("id")
        if not chat_id or not text.startswith("/"):
            return

        cmd = text.split()[0].lower()
        if cmd in ("/start", "/help"):
            reply = (
                "🛡️ <b>GÖKBÖRÜ AI Bildirim Botu Aktif</b>\n\n"
                "Tespit edilen sigara/tütün ihlalleri fotoğraf ve zaman bilgisiyle otomatik iletilir.\n"
                "Anlık sistem durumu için <code>/durum</code> yazabilirsiniz."
            )
        elif cmd == "/durum":
            st = self._status_provider() if self._status_provider else {}
            engine_lbl = st.get("ai_backend", "Hazır")
            fps_val = st.get("fps", 0.0)
            alarms = st.get("total_alarms", 0)
            mtx = "Aktif (WebRTC/HLS)" if st.get("mediamtx_online") else "Beklemede"
            reply = (
                "📊 <b>GÖKBÖRÜ Sistem Durumu</b>\n\n"
                f"⚡ <b>AI Motoru:</b> {engine_lbl}\n"
                f"🎞️ <b>Anlık FPS:</b> {fps_val}\n"
                f"📡 <b>MediaMTX:</b> {mtx}\n"
                f"🚨 <b>Toplam İhlal:</b> {alarms}"
            )
        else:
            return

        try:
            await client.post(
                f"{self.base_url}/sendMessage",
                json={"chat_id": chat_id, "text": reply, "parse_mode": "HTML"},
            )
        except Exception:
            pass


telegram_service = TelegramNotificationService()
