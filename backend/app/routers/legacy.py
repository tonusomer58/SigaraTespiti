import asyncio
import glob
import json
import os
import re
import socket
import threading
import time
from datetime import datetime
from typing import Any, Dict, List, Optional
import cv2
from fastapi import APIRouter, Depends, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.app.config import settings
from backend.app.database import get_db, SessionLocal
from backend.app.models.violation import Violation
from backend.app.models.camera import Camera

router = APIRouter(tags=["GÖKBÖRÜ Web & Mobil Yönetim Konsolu (Legacy Uyum)"])

# Canlı sistem referansı (app/main.py tarafından atanacak)
active_system = None


class _LocalWebcamBroadcaster:
    """Bilgisayar web kamerasını (index 0) çoklu tarayıcı sekmesine paylaşan hafif MJPEG yayıncısı."""

    def __init__(self, index: int = 0):
        self.index = index
        self.lock = threading.Lock()
        self.cond = threading.Condition(self.lock)
        self.latest_jpeg: Optional[bytes] = None
        self.latest_seq: int = 0
        self.clients: int = 0
        self.running: bool = False
        self.thread: Optional[threading.Thread] = None

    def _capture_loop(self):
        cap = cv2.VideoCapture(self.index, cv2.CAP_DSHOW) if os.name == "nt" else cv2.VideoCapture(self.index)
        if not cap.isOpened():
            cap.release()
            cap = cv2.VideoCapture(self.index)
        if not cap.isOpened():
            with self.lock:
                self.running = False
                self.cond.notify_all()
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 360)
        try:
            while True:
                with self.lock:
                    if self.clients <= 0:
                        break
                ok, frame = cap.read()
                if not ok or frame is None:
                    time.sleep(0.08)
                    continue

                ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                cv2.rectangle(frame, (0, 0), (frame.shape[1], 28), (11, 17, 32), -1)
                cv2.circle(frame, (14, 14), 5, (0, 229, 255), -1)
                cv2.putText(
                    frame,
                    f"WEBCAM 0  |  CANLI  |  {ts}",
                    (28, 19),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (226, 232, 240),
                    1,
                    cv2.LINE_AA,
                )

                ok_enc, buf = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
                if ok_enc:
                    with self.lock:
                        self.latest_jpeg = buf.tobytes()
                        self.latest_seq += 1
                        self.cond.notify_all()
                time.sleep(0.03)
        finally:
            cap.release()
            with self.lock:
                self.running = False
                self.cond.notify_all()

    def stream(self):
        with self.lock:
            self.clients += 1
            if not self.running:
                self.running = True
                self.thread = threading.Thread(target=self._capture_loop, daemon=True)
                self.thread.start()

        last_seq = -1
        try:
            while True:
                with self.lock:
                    if self.latest_seq == last_seq and self.running:
                        self.cond.wait(timeout=1.0)
                    jpg = self.latest_jpeg
                    seq = self.latest_seq
                    still_running = self.running
                if jpg is not None and seq != last_seq:
                    last_seq = seq
                    yield (
                        b"--frame\r\n"
                        b"Content-Type: image/jpeg\r\n"
                        + f"Content-Length: {len(jpg)}\r\n\r\n".encode("ascii")
                        + jpg
                        + b"\r\n"
                    )
                elif not still_running:
                    break
        finally:
            with self.lock:
                self.clients = max(0, self.clients - 1)


_webcam_broadcaster = _LocalWebcamBroadcaster(index=0)


def get_lan_ips() -> List[str]:
    """Return local LAN IPv4 addresses so user can open the mobile panel from phone."""
    ips: List[str] = []
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except Exception:
        pass
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        if not ip.startswith("127.") and ip not in ips:
            ips.insert(0, ip)
    except Exception:
        pass
    return ips or ["127.0.0.1"]


class SourceReq(BaseModel):
    source: str
    stride: int = 1
    loop: bool = True
    realtime: bool = True


class ConfigReq(BaseModel):
    cig_conf: float = 0.35
    consec: int = 10


class FlagReq(BaseModel):
    status: str  # CONFIRMED | DISPATCHED | FALSE_POSITIVE
    operator_notes: Optional[str] = None


def _normalize_flag_status(raw_status: str) -> str:
    s = (raw_status or "").strip().lower()
    mapping = {
        "confirmed": "CONFIRMED",
        "dispatched": "DISPATCHED",
        "false_positive": "FALSE_POSITIVE",
        "false_alarm": "FALSE_POSITIVE",
        "new": "CONFIRMED",
    }
    return mapping.get(s, (raw_status or "CONFIRMED").strip().upper())


def _violation_to_legacy_dict(v: Violation) -> Dict[str, Any]:
    return {
        "id": v.id,
        "camera_id": v.camera_id,
        "camera_name": v.camera.name if v.camera else None,
        "camera_location": v.camera.location if v.camera else None,
        "timestamp": v.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "track_id": v.track_id,
        "conf": v.conf,
        "y_rel": v.y_rel,
        "crowd_person_count": v.crowd_person_count,
        "source": v.source,
        "snapshot_url": v.snapshot_url,
        "person_crop_url": v.person_crop_url,
        "telegram_json_url": v.telegram_json_url,
        "telegram_caption": v.telegram_caption,
        "clip_url": v.clip_url,
        "operator_notes": v.operator_notes,
        "status": v.status,
    }


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
async def index_page():
    dist_index = os.path.join(settings.WEB_DIR, "dist", "index.html")
    index_file = dist_index if os.path.exists(dist_index) else os.path.join(settings.WEB_DIR, "index.html")
    if os.path.exists(index_file):
        with open(index_file, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>GÖKBÖRÜ AI — Web Paneli Bulunamadı</h1>"


@router.get("/mobile", response_class=HTMLResponse, include_in_schema=False)
async def mobile_page():
    mob_file = os.path.join(settings.WEB_DIR, "mobile.html")
    if os.path.exists(mob_file):
        with open(mob_file, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>GÖKBÖRÜ AI — Mobil Paneli Bulunamadı</h1>"


@router.get("/stream", include_in_schema=False)
async def mjpeg_stream(request: Request):
    """Düşük bant genişliği veya tarayıcı doğrudan asenkron MJPEG akış desteği."""
    if active_system is None:
        raise HTTPException(status_code=503, detail="AI Akış motoru henüz hazır değil.")

    async def frame_generator():
        waiter = asyncio.Event()
        active_system.jpeg_async_waiters.add(waiter)
        last_seq = -1
        last_sent_t = 0.0
        try:
            while True:
                if await request.is_disconnected():
                    break
                seq = active_system.latest_jpeg_seq
                if seq == last_seq:
                    waiter.clear()
                    if active_system.latest_jpeg_seq == last_seq:
                        try:
                            await asyncio.wait_for(waiter.wait(), timeout=1.0)
                        except asyncio.TimeoutError:
                            pass
                    seq = active_system.latest_jpeg_seq
                jpg = active_system.latest_jpeg
                now_t = time.time()
                if jpg is not None and (seq != last_seq or (now_t - last_sent_t) >= 1.5):
                    last_seq = seq
                    last_sent_t = now_t
                    yield (
                        b"--frame\r\n"
                        b"Content-Type: image/jpeg\r\n"
                        + f"Content-Length: {len(jpg)}\r\n\r\n".encode("ascii")
                        + jpg
                        + b"\r\n"
                    )
        finally:
            active_system.jpeg_async_waiters.discard(waiter)

    return StreamingResponse(
        frame_generator(),
        media_type="multipart/x-mixed-replace; boundary=frame",
        headers={
            "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
            "Pragma": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/stream/webcam", include_in_schema=False)
async def webcam_mjpeg_stream(request: Request):
    """Bilgisayarın dahili web kamerasını (index 0) canlı MJPEG olarak yayınlar."""
    if active_system is not None and str(getattr(active_system, "source", "")).strip() == "0":
        return await mjpeg_stream(request)
    return StreamingResponse(
        _webcam_broadcaster.stream(),
        media_type="multipart/x-mixed-replace; boundary=frame",
        headers={
            "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
            "Pragma": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    await websocket.accept()
    if active_system is not None:
        active_system.ws_clients.add(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        if active_system is not None:
            active_system.ws_clients.discard(websocket)
    except Exception:
        if active_system is not None:
            active_system.ws_clients.discard(websocket)


@router.get("/api/snapshot.jpg", include_in_schema=False)
def api_latest_snapshot():
    """Flutter ve düşük bantlı istemciler için son işlenen canlı HUD JPEG karesini tekil fotoğraf olarak döner."""
    if active_system is None or active_system.latest_jpeg is None:
        raise HTTPException(status_code=503, detail="Henüz canlı kare hazır değil.")
    from fastapi.responses import Response
    return Response(
        content=active_system.latest_jpeg,
        media_type="image/jpeg",
        headers={"Cache-Control": "no-store, no-cache, must-revalidate, max-age=0"},
    )


@router.get("/api/status", summary="Sistem ve Telemetri Durumu")
def api_status(db: Session = Depends(get_db)):
    ips = get_lan_ips()
    test_videos_dir = os.path.join(settings.BASE_DIR, "test_videos")
    presets = [
        {"label": os.path.basename(p), "value": f"test_videos/{os.path.basename(p)}"}
        for p in sorted(glob.glob(os.path.join(test_videos_dir, "*.mp4")))
        if "_annotated" not in p
    ]

    total_violations = db.query(Violation).count()

    if active_system is not None:
        return {
            "connected": active_system.connected,
            "running": active_system.running,
            "source": active_system.source,
            "stride": active_system.stride,
            "loop": active_system.loop_file,
            "realtime": active_system.realtime_file,
            "connection_msg": active_system.connection_msg,
            "fps": round(active_system.fps, 1),
            "is_recording": active_system.manual_rec_writer is not None,
            "cig_conf": active_system.engine.cig_conf,
            "consec": active_system.engine.consecutive_threshold,
            "total_alarms": total_violations,
            "total_clips": len(active_system.clips),
            "lan_urls": [f"http://{ip}:{settings.PORT}" for ip in ips],
            "mobile_urls": [f"http://{ip}:{settings.PORT}/mobile" for ip in ips],
            "preset_videos": presets,
            "mediamtx_webrtc": f"http://localhost:{settings.MEDIAMTX_WEBRTC_PORT}/cam1/whep",
            "mediamtx_hls": f"http://localhost:{settings.MEDIAMTX_HLS_PORT}/cam1/index.m3u8"
        }
    return {
        "connected": False,
        "running": False,
        "source": "N/A",
        "connection_msg": "Beklemede",
        "fps": 0.0,
        "is_recording": False,
        "total_alarms": total_violations,
        "lan_urls": [f"http://{ip}:{settings.PORT}" for ip in ips],
        "mobile_urls": [f"http://{ip}:{settings.PORT}/mobile" for ip in ips],
        "preset_videos": presets,
    }


@router.post("/api/source", summary="Video Kaynağını Değiştir")
def api_switch_source(req: SourceReq):
    if active_system is None:
        raise HTTPException(status_code=503, detail="AI Akış motoru hazır değil.")
    active_system.start_stream(source=req.source, stride=req.stride, loop_file=req.loop, realtime_file=req.realtime)
    return {"ok": True, "source": active_system.source}


@router.post("/api/stop", summary="Akışı Durdur")
def api_stop_stream():
    if active_system is not None:
        active_system.stop_stream()
    return {"ok": True}


@router.post("/api/config", summary="Model Eşiklerini Güncelle")
def api_update_config(req: ConfigReq):
    if active_system is None:
        raise HTTPException(status_code=503, detail="AI Akış motoru hazır değil.")
    with active_system.engine_lock:
        active_system.engine.cig_conf = max(0.15, min(0.90, float(req.cig_conf)))
        active_system.engine.consecutive_threshold = max(1, min(30, int(req.consec)))
    return {"ok": True, "cig_conf": active_system.engine.cig_conf, "consec": active_system.engine.consecutive_threshold}


@router.post("/api/record/start")
def api_rec_start():
    if active_system is None:
        raise HTTPException(status_code=503, detail="AI Akış motoru hazır değil.")
    return active_system.start_manual_recording()


@router.post("/api/record/stop")
def api_rec_stop():
    if active_system is None:
        raise HTTPException(status_code=503, detail="AI Akış motoru hazır değil.")
    rec = active_system.stop_manual_recording()
    return {"recording": False, "clip": rec}


@router.get("/api/violations", summary="Tüm İhlaller (PostgreSQL Destekli)")
def api_violations(page: int = 1, limit: Optional[int] = None, db: Session = Depends(get_db)):
    """Ön yüzün ve mobil istemcinin beklediği JSON formatında ihlalleri PostgreSQL'den döner."""
    query = db.query(Violation).order_by(Violation.timestamp.desc())
    total = query.count()
    if limit is not None and limit > 0:
        safe_page = max(1, page)
        safe_limit = min(200, max(1, limit))
        violations = query.offset((safe_page - 1) * safe_limit).limit(safe_limit).all()
    else:
        violations = query.limit(200).all()
    events_list = [_violation_to_legacy_dict(v) for v in violations]
    return {"events": events_list, "total": total, "page": page}


@router.post("/api/violations/{alert_id}/flag", summary="İhlal Durumu Güncelle (PostgreSQL)")
@router.post("/api/violations/{alert_id}/status", summary="İhlal Durumu Güncelle (Mobil Uyum)", include_in_schema=False)
def api_flag_violation(alert_id: str, req: FlagReq, db: Session = Depends(get_db)):
    v = db.query(Violation).filter(Violation.id == alert_id).first()
    if not v:
        raise HTTPException(status_code=404, detail="İhlal bulunamadı")

    target_status = _normalize_flag_status(req.status)
    if target_status not in {"CONFIRMED", "DISPATCHED", "FALSE_POSITIVE"}:
        raise HTTPException(status_code=400, detail="Geçersiz durum değeri.")

    v.status = target_status
    if req.operator_notes is not None:
        v.operator_notes = req.operator_notes
    db.commit()
    db.refresh(v)

    ev_dict = _violation_to_legacy_dict(v)
    if active_system is not None:
        for ev in active_system.events:
            if ev.get("id") == alert_id:
                ev["status"] = target_status
                if req.operator_notes is not None:
                    ev["operator_notes"] = req.operator_notes
                break
        active_system._save_json(settings.EVENTS_JSON, active_system.events[:200])
        active_system.broadcast_ws({"type": "violation_updated", "event": ev_dict})

    return {"ok": True, "event": ev_dict}


@router.get("/api/recordings")
def api_recordings():
    if active_system is not None:
        return {"recordings": active_system.clips}
    return {"recordings": []}


@router.post("/api/upload-video")
async def api_upload_video(request: Request, filename: str = "telefon_kaydi.mp4", stride: int = 2):
    if active_system is None:
        raise HTTPException(status_code=503, detail="AI Akış motoru hazır değil.")
    safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", os.path.basename(filename)) or "telefon_kaydi.mp4"
    raw_path = os.path.join(settings.UPLOADS_DIR, f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{safe_name}")
    with open(raw_path, "wb") as f:
        async for chunk in request.stream():
            f.write(chunk)
    if os.path.getsize(raw_path) < 1024:
        raise HTTPException(status_code=400, detail="Boş veya geçersiz video dosyası")
    rec = await asyncio.to_thread(active_system.process_uploaded_video, raw_path, safe_name, max(1, min(4, stride)))
    return {"ok": True, "recording": rec}


@router.post("/api/clear-history")
def api_clear_history(db: Session = Depends(get_db)):
    db.query(Violation).delete()
    db.commit()
    if active_system is not None:
        active_system.events.clear()
        active_system.clips.clear()
        active_system._save_json(settings.EVENTS_JSON, [])
        active_system._save_json(settings.CLIPS_JSON, [])
    return {"ok": True}
