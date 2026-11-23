import argparse
import asyncio
import collections
import glob
import json
import os
import re
import socket
import threading
import time
import urllib.request
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any, Dict, List, Optional, Set, Tuple

os.environ.setdefault("OPENCV_FFMPEG_CAPTURE_OPTIONS", "rtsp_transport;tcp|fflags;nobuffer|flags;low_delay|timeout;4000000")

import cv2
import numpy as np
import uvicorn
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from gokboru_detector import GokboruEngine

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(BASE_DIR, "web")
RECORDINGS_DIR = os.path.join(BASE_DIR, "recordings")
ALERTS_IMG_DIR = os.path.join(RECORDINGS_DIR, "alerts")
CLIPS_DIR = os.path.join(RECORDINGS_DIR, "clips")
UPLOADS_DIR = os.path.join(RECORDINGS_DIR, "uploads")
TEST_VIDEOS_DIR = os.path.join(BASE_DIR, "test_videos")
EVENTS_JSON = os.path.join(RECORDINGS_DIR, "events_log.json")
CLIPS_JSON = os.path.join(RECORDINGS_DIR, "clips_log.json")

for _d in (WEB_DIR, ALERTS_IMG_DIR, CLIPS_DIR, UPLOADS_DIR):
    os.makedirs(_d, exist_ok=True)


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


def open_browser_mp4_writer(out_path: str, fps: float, width: int, height: int) -> Tuple[cv2.VideoWriter, Tuple[int, int]]:
    """Open an H.264 MP4 writer (MSMF on Windows, avc1/H264 on POSIX, mp4v fallback)."""
    ew = max(2, width - (width % 2))
    eh = max(2, height - (height % 2))
    safe_fps = max(5.0, min(60.0, float(fps or 20.0)))

    if os.name == "nt":
        writer = cv2.VideoWriter(out_path, cv2.CAP_MSMF, cv2.VideoWriter_fourcc(*"H264"), safe_fps, (ew, eh))
        if writer.isOpened():
            return writer, (ew, eh)
        writer.release()
    else:
        for codec in ("avc1", "H264"):
            writer = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*codec), safe_fps, (ew, eh))
            if writer.isOpened():
                return writer, (ew, eh)
            writer.release()

    writer = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*"mp4v"), safe_fps, (ew, eh))
    return writer, (ew, eh)


def normalize_flag_status(raw_status: str) -> str:
    s = (raw_status or "").strip().lower()
    mapping = {
        "confirmed": "CONFIRMED",
        "dispatched": "DISPATCHED",
        "false_positive": "FALSE_POSITIVE",
        "false_alarm": "FALSE_POSITIVE",
        "new": "CONFIRMED",
    }
    return mapping.get(s, (raw_status or "CONFIRMED").strip().upper())


def write_even_frame(writer: cv2.VideoWriter, frame: np.ndarray, size: Tuple[int, int]):
    ew, eh = size
    if frame.shape[1] != ew or frame.shape[0] != eh:
        frame = cv2.resize(frame, (ew, eh))
    writer.write(frame)


def is_live_network_or_cam(source_str: str) -> bool:
    s = source_str.strip().lower()
    return s.isdigit() or s.startswith(("http://", "https://", "rtsp://", "rtmp://"))


def resolve_source_candidates(source_str: str) -> List[Any]:
    """Handle webcam index, local video paths, and common IP Webcam URL variants."""
    s = source_str.strip()
    if s.isdigit():
        return [int(s)]
    if s.lower().startswith(("http://", "https://")):
        cands = [s]
        stripped = s.rstrip("/")
        if not stripped.endswith(("/video", "/videofeed", "/mjpeg", ".mjpg")):
            cands.append(stripped + "/video")
            cands.append(stripped + "/videofeed")
        return cands
    if not os.path.isabs(s) and os.path.exists(os.path.join(BASE_DIR, s)):
        return [os.path.join(BASE_DIR, s)]
    return [s]


def draw_live_hud(frame: np.ndarray, fps: float, source_label: str, is_rec: bool, total_alarms: int) -> np.ndarray:
    """Draw a sleek, unobtrusive top CCTV telemetry strip in-place (fast ROI blend)."""
    out = frame
    h, w = out.shape[:2]
    bar_h = min(30, h)
    roi = out[:bar_h]
    dark = np.full_like(roi, (11, 17, 32))
    cv2.addWeighted(dark, 0.72, roi, 0.28, 0, roi)

    cv2.circle(out, (16, 15), 5, (48, 68, 255) if is_rec else (0, 229, 255), -1)
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    tag = "REC" if is_rec else "CANLI"
    short_src = source_label if len(source_label) <= 28 else "..." + source_label[-25:]
    txt = f"GOKBORU {tag} | {short_src} | {fps:.1f} FPS | Ihlal: {total_alarms} | {ts}"
    cv2.putText(out, txt, (28, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (235, 244, 255), 1, cv2.LINE_AA)
    return out


class GokboruLiveSystem:
    def __init__(self, weights_path: str, initial_source: str = "test_videos/walk_night_sidewalk_32s.mp4", cig_conf: float = 0.35, consec: int = 10, imgsz: int = 640):
        self.engine = GokboruEngine(
            weights_path=weights_path,
            imgsz=imgsz,
            cig_conf=cig_conf,
            consecutive_threshold=consec,
            alerts_dir=ALERTS_IMG_DIR,
        )
        self.engine_lock = threading.Lock()
        self.state_lock = threading.Lock()

        self.source: str = initial_source
        self.stride: int = 1
        self.loop_file: bool = True
        self.realtime_file: bool = True

        self.running: bool = False
        self.stop_event = threading.Event()
        self.worker_thread: Optional[threading.Thread] = None
        self.reader_thread: Optional[threading.Thread] = None

        self.raw_cond = threading.Condition()
        self.raw_lock = self.raw_cond
        self.latest_raw_frame: Optional[np.ndarray] = None
        self.latest_raw_jpg: Optional[bytes] = None
        self.latest_raw_seq: int = 0
        self.source_fps: float = 25.0
        self.connected: bool = False
        self.connection_msg: str = "Hazır"

        self.jpeg_cond = threading.Condition()
        self.latest_jpeg: Optional[bytes] = None
        self.latest_jpeg_seq: int = 0
        self.jpeg_async_waiters: Set[asyncio.Event] = set()

        self.overlay_lock = threading.Lock()
        self.latest_overlays: List[Dict[str, Any]] = []
        self.latest_overlays_ts: float = 0.0
        self.rec_lock = threading.Lock()

        self.fps: float = 0.0
        self.ai_fps: float = 0.0
        self.active_tracks: List[Dict[str, Any]] = []

        # Ring buffer (~3s @ <=18fps, resized <=800px) for low-RAM pre-violation clips
        self.ring_buffer: collections.deque = collections.deque(maxlen=55)
        self.last_rec_write_t: float = 0.0
        self.auto_clip_writer: Optional[cv2.VideoWriter] = None
        self.auto_clip_size: Tuple[int, int] = (640, 480)
        self.auto_clip_until: float = 0.0
        self.auto_clip_alert_id: Optional[str] = None
        self.auto_clip_filename: Optional[str] = None

        # Manual presentation recording
        self.manual_rec_writer: Optional[cv2.VideoWriter] = None
        self.manual_rec_size: Tuple[int, int] = (640, 480)
        self.manual_rec_filename: Optional[str] = None
        self.manual_rec_started_at: Optional[float] = None

        self.events: List[Dict[str, Any]] = self._load_events()
        self.clips: List[Dict[str, Any]] = self._load_json(CLIPS_JSON)

        self.ws_loop: Optional[asyncio.AbstractEventLoop] = None
        self.ws_clients: Set[WebSocket] = set()

        # MediaMTX + FFmpeg canlı RTSP -> WebRTC/HLS yayın köprüsü
        self.mediamtx_manager = None
        self.rtsp_bridge = None

    def flag_violation_status(
        self, alert_id: str, new_status: str, operator_notes: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Web/Mobil paneli veya Telegram buton tıklamasından gelen ihlal durumunu DB + bellek + WS üzerinde günceller."""
        found_ev = None
        for ev in self.events:
            if ev["id"] == alert_id:
                ev["status"] = new_status
                if operator_notes is not None:
                    ev["operator_notes"] = operator_notes
                found_ev = ev
                break
        if found_ev is not None:
            self._save_json(EVENTS_JSON, self.events[:200])

        db_updated = False
        try:
            from backend.app.database import SessionLocal
            from backend.app.models import Violation
            with SessionLocal() as db:
                db_v = db.query(Violation).filter(Violation.id == alert_id).first()
                if db_v:
                    db_v.status = new_status
                    if operator_notes is not None and hasattr(db_v, "operator_notes"):
                        db_v.operator_notes = operator_notes
                    db.commit()
                    db_updated = True
                    if found_ev is None:
                        found_ev = {
                            "id": db_v.id,
                            "status": db_v.status,
                            "track_id": db_v.track_id,
                        }
        except Exception:
            pass

        if found_ev is not None or db_updated:
            self.broadcast_ws({"type": "violation_updated", "event": found_ev or {"id": alert_id, "status": new_status}})
            return found_ev or {"id": alert_id, "status": new_status}
        return None

    def _load_events(self) -> List[Dict[str, Any]]:
        """PostgreSQL / SQLAlchemy `ihlaller` tablosundan ihlal kayıtlarını çeker; fallback olarak events_log.json kullanır."""
        try:
            from backend.app.database import SessionLocal, init_db
            from backend.app.models import Violation
            init_db()
            with SessionLocal() as db:
                violations = db.query(Violation).order_by(Violation.timestamp.desc()).limit(200).all()
                if violations:
                    return [
                        {
                            "id": v.id,
                            "timestamp": v.timestamp.strftime("%Y-%m-%d %H:%M:%S") if isinstance(v.timestamp, datetime) else str(v.timestamp),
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
                            "status": v.status,
                        }
                        for v in violations
                    ]
        except Exception:
            pass
        return self._load_json(EVENTS_JSON)

    @staticmethod
    def _load_json(path: str) -> List[Dict[str, Any]]:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        return data
            except Exception:
                pass
        return []

    def _save_json(self, path: str, data: List[Dict[str, Any]]):
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)

    def _persist_violation_to_db(self, ev: Dict[str, Any]):
        """Yeni tespit edilen ihlali PostgreSQL / SQLAlchemy `ihlaller` tablosuna kaydeder ve bildirim tetikler."""
        try:
            from backend.app.database import SessionLocal
            from backend.app.models import Violation, Camera
            with SessionLocal() as db:
                cam = db.query(Camera).first()
                cam_id = cam.id if cam else 1
                cam_name = cam.name if cam else "Güvenlik Kamerası"
                cam_loc = cam.location if cam else "Kapalı Alan"
                v = Violation(
                    id=ev["id"],
                    camera_id=cam_id,
                    track_id=int(ev.get("track_id", 0)),
                    timestamp=datetime.now(),
                    conf=float(ev.get("conf", 0.0)),
                    y_rel=float(ev.get("y_rel", 0.0)),
                    crowd_person_count=int(ev.get("crowd_person_count", 1)),
                    source=str(ev.get("source", "")),
                    snapshot_url=ev.get("snapshot_url", ""),
                    person_crop_url=ev.get("person_crop_url"),
                    clip_url=ev.get("clip_url"),
                    status=ev.get("status", "CONFIRMED"),
                    telegram_caption=ev.get("telegram_caption", ""),
                    telegram_json_url=ev.get("telegram_json_url")
                )
                db.add(v)
                db.commit()

            try:
                from backend.queue.memory_queue import memory_queue
                if self.ws_loop is not None:
                    asyncio.run_coroutine_threadsafe(
                        memory_queue.enqueue(
                            violation_dict=ev,
                            channels=["telegram", "fcm"],
                            camera_name=cam_name,
                            location=cam_loc
                        ),
                        self.ws_loop
                    )
            except Exception:
                pass
        except Exception:
            pass

    @staticmethod
    def _ensure_db_initialized():
        try:
            from backend.app.database import init_db
            init_db()
        except Exception:
            pass

    @staticmethod
    def _sync_clip_to_db(alert_id: Optional[str], clip_url: str):
        if not alert_id or not clip_url:
            return
        try:
            from backend.app.database import SessionLocal
            from backend.app.models import Violation
            with SessionLocal() as db:
                v = db.query(Violation).filter(Violation.id == alert_id).first()
                if v:
                    v.clip_url = clip_url
                    db.commit()
        except Exception:
            pass

    @staticmethod
    def _sync_flag_to_db(alert_id: str, status_val: str, operator_notes: Optional[str] = None):
        try:
            from backend.app.database import SessionLocal
            from backend.app.models import Violation
            with SessionLocal() as db:
                v = db.query(Violation).filter(Violation.id == alert_id).first()
                if v:
                    v.status = status_val
                    if operator_notes is not None:
                        v.operator_notes = operator_notes
                    db.commit()
        except Exception:
            pass

    @staticmethod
    def _clear_db_violations():
        try:
            from backend.app.database import SessionLocal
            from backend.app.models import Violation
            with SessionLocal() as db:
                db.query(Violation).delete()
                db.commit()
        except Exception:
            pass

    def broadcast_ws(self, payload: Dict[str, Any]):
        if self.ws_loop is None or not self.ws_clients:
            return
        msg = json.dumps(payload, ensure_ascii=False)
        for ws in list(self.ws_clients):
            asyncio.run_coroutine_threadsafe(self._safe_ws_send(ws, msg), self.ws_loop)

    async def _safe_ws_send(self, ws: WebSocket, msg: str):
        try:
            await ws.send_text(msg)
        except Exception:
            self.ws_clients.discard(ws)

    def reset_tracker(self):
        with self.engine_lock:
            self.engine.tracks.clear()
            try:
                if getattr(self.engine.model, "predictor", None) and getattr(self.engine.model.predictor, "trackers", None):
                    for tr in self.engine.model.predictor.trackers:
                        tr.reset()
            except Exception:
                pass

    def start_stream(self, source: Optional[str] = None, stride: Optional[int] = None, loop_file: Optional[bool] = None, realtime_file: Optional[bool] = None):
        self.stop_stream()
        with self.state_lock:
            if source is not None:
                self.source = source.strip()
            if stride is not None:
                self.stride = max(1, int(stride))
            if loop_file is not None:
                self.loop_file = bool(loop_file)
            if realtime_file is not None:
                self.realtime_file = bool(realtime_file)
            self.stop_event.clear()
            self.running = True
            self.connected = False
            self.connection_msg = f"Bağlanıyor: {self.source}"

        self.reset_tracker()
        self.ring_buffer.clear()
        with self.overlay_lock:
            self.latest_overlays = []
            self.latest_overlays_ts = 0.0
        with self.raw_cond:
            self.latest_raw_frame = None
            self.latest_raw_jpg = None
            self.raw_cond.notify_all()

        if is_live_network_or_cam(self.source):
            self.reader_thread = threading.Thread(target=self._live_reader_loop, daemon=True)
            self.reader_thread.start()
            self.worker_thread = threading.Thread(target=self._live_inference_loop, daemon=True)
            self.worker_thread.start()
        else:
            self.worker_thread = threading.Thread(target=self._file_inference_loop, daemon=True)
            self.worker_thread.start()

    def stop_stream(self):
        self.stop_manual_recording()
        self._finalize_auto_clip()
        self.stop_event.set()
        self.running = False
        with self.raw_cond:
            self.raw_cond.notify_all()
        with self.jpeg_cond:
            self.jpeg_cond.notify_all()
        for th in (self.worker_thread, self.reader_thread):
            if th is not None and th.is_alive():
                th.join(timeout=3.0)
        self.worker_thread = None
        self.reader_thread = None
        self.connected = False
        self.fps = 0.0
        self.active_tracks = []
        self.connection_msg = "Durduruldu"

    def _open_capture(self) -> Tuple[Optional[cv2.VideoCapture], str]:
        for cand in resolve_source_candidates(self.source):
            if self.stop_event.is_set():
                return None, ""
            cap = cv2.VideoCapture(cand)
            try:
                if isinstance(cand, int):
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
                    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                elif isinstance(cand, str) and cand.lower().startswith(("http", "rtsp")):
                    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            except Exception:
                pass
            if cap.isOpened():
                ok, fr = cap.read()
                if ok and fr is not None:
                    with self.raw_cond:
                        self.latest_raw_frame = fr
                        self.latest_raw_seq += 1
                        self.raw_cond.notify_all()
                    return cap, str(cand)
            cap.release()
        return None, ""

    def _try_http_mjpeg_stream(self, url: str) -> bool:
        """
        Zero-lag direct socket MJPEG reader for phone IP Webcam (http://IP:8080/video).
        Stores only the newest raw JPEG packet so Wi-Fi bursts never queue or stall cap.read().
        """
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "GokboruLive/1.0"})
            resp = urllib.request.urlopen(req, timeout=3.5)
        except Exception:
            return False

        ctype = (resp.headers.get("Content-Type") or "").lower()
        if "multipart/x-mixed-replace" not in ctype and "image/jpeg" not in ctype:
            resp.close()
            return False

        self.connected = True
        self.source_fps = 30.0
        self.connection_msg = f"Canlı IP Akış ({url})"

        if "image/jpeg" in ctype:
            resp.close()
            while not self.stop_event.is_set():
                try:
                    with urllib.request.urlopen(req, timeout=2.5) as r2:
                        jpg_bytes = r2.read()
                    if jpg_bytes.startswith(b"\xff\xd8"):
                        with self.raw_cond:
                            self.latest_raw_jpg = jpg_bytes
                            self.latest_raw_frame = None
                            self.latest_raw_seq += 1
                            self.raw_cond.notify_all()
                except Exception:
                    self.connected = False
                    self.connection_msg = "IP kamera yanıt vermiyor, yeniden bağlanılıyor..."
                    return True
            return True

        buf = bytearray()
        try:
            while not self.stop_event.is_set():
                chunk = resp.read(32768)
                if not chunk:
                    break
                buf.extend(chunk)
                # Guard against corrupt non-JPEG bloat
                if len(buf) > 2_500_000:
                    last_soi = buf.rfind(b"\xff\xd8")
                    buf = buf[last_soi:] if last_soi >= 0 else bytearray()

                # Extract the latest complete JPEG frame in buf and drop older backlog packets
                newest_jpg = None
                while True:
                    soi = buf.find(b"\xff\xd8")
                    if soi < 0:
                        if len(buf) > 4:
                            del buf[:-2]
                        break
                    eoi = buf.find(b"\xff\xd9", soi + 2)
                    if eoi < 0:
                        if soi > 0:
                            del buf[:soi]
                        break
                    newest_jpg = bytes(buf[soi : eoi + 2])
                    del buf[: eoi + 2]

                if newest_jpg is not None:
                    with self.raw_cond:
                        self.latest_raw_jpg = newest_jpg
                        self.latest_raw_frame = None
                        self.latest_raw_seq += 1
                        self.raw_cond.notify_all()
        except Exception:
            pass
        finally:
            resp.close()

        self.connected = False
        self.connection_msg = "Wi-Fi akışı kesildi, yeniden bağlanılıyor..."
        return True

    def _live_reader_loop(self):
        """Continuously drains network/camera frames to keep latency minimal and auto-reconnects on drops."""
        while not self.stop_event.is_set():
            # Fast-path direct MJPEG reader for http/https IP Webcam streams
            if self.source.strip().lower().startswith(("http://", "https://")):
                handled = False
                for cand in resolve_source_candidates(self.source):
                    if self.stop_event.is_set():
                        return
                    if isinstance(cand, str) and self._try_http_mjpeg_stream(cand):
                        handled = True
                        break
                if handled:
                    time.sleep(0.5)
                    continue

            cap, used = self._open_capture()
            if cap is None:
                self.connected = False
                self.connection_msg = f"Kamera bekleniyor / yeniden deneniyor: {self.source}"
                self._publish_placeholder("KAMERA BAGLANTISI BEKLENIYOR", f"Kaynak: {self.source} | IP Webcam / RTSP baslatildiginda otomatik baglanir")
                time.sleep(1.2)
                continue

            fps = cap.get(cv2.CAP_PROP_FPS)
            self.source_fps = fps if fps and 2.0 <= fps <= 120.0 else 30.0
            self.connected = True
            self.connection_msg = f"Canlı Bağlı ({used})"

            disp_times: collections.deque = collections.deque(maxlen=60)
            while not self.stop_event.is_set():
                ok, fr = cap.read()
                if not ok or fr is None:
                    self.connected = False
                    self.connection_msg = "Akış kesildi, yeniden bağlanılıyor..."
                    break
                with self.raw_cond:
                    self.latest_raw_frame = fr
                    self.latest_raw_jpg = None
                    self.latest_raw_seq += 1
                    self.raw_cond.notify_all()

                now_p = time.perf_counter()
                disp_times.append(now_p)
                while len(disp_times) > 2 and (now_p - disp_times[0]) > 1.5:
                    disp_times.popleft()
                if len(disp_times) >= 2:
                    span = max(1e-3, disp_times[-1] - disp_times[0])
                    real_fps = (len(disp_times) - 1) / span
                else:
                    real_fps = self.source_fps
                self.fps = real_fps
                self._publish_live_display_frame(fr, real_fps)
            cap.release()

    def _live_inference_loop(self):
        last_seq = -1
        t_last = time.perf_counter()
        ai_fps_smooth = 0.0

        while not self.stop_event.is_set():
            jpg_pkt = None
            fr = None
            with self.raw_cond:
                if self.latest_raw_seq == last_seq:
                    self.raw_cond.wait(timeout=0.05)
                seq = self.latest_raw_seq
                if seq != last_seq:
                    if self.latest_raw_jpg is not None:
                        jpg_pkt = self.latest_raw_jpg
                    elif self.latest_raw_frame is not None:
                        fr = self.latest_raw_frame.copy()

            if jpg_pkt is not None:
                fr = cv2.imdecode(np.frombuffer(jpg_pkt, np.uint8), cv2.IMREAD_COLOR)

            if fr is None:
                continue

            last_seq = seq
            fh, fw = fr.shape[:2]
            max_w = max(640, int(getattr(self.engine, "imgsz", 640)))
            if fw > max_w:
                nh = max(2, int(fh * (float(max_w) / fw)))
                nh -= nh % 2
                fr = cv2.resize(fr, (max_w, nh), interpolation=cv2.INTER_LINEAR)

            now = time.time()
            with self.engine_lock:
                annotated, events = self.engine.process_frame(fr, now=now, source_name=self.source)
                packets = list(self.engine.last_violation_packets)
                overlays = list(self.engine.last_overlays)
                track_snapshot = [
                    {
                        "track_id": k,
                        "state": v.state,
                        "frames": v.consecutive_frames,
                        "threshold": self.engine.consecutive_threshold,
                    }
                    for k, v in self.engine.tracks.items()
                ]

            with self.overlay_lock:
                self.latest_overlays = overlays
                self.latest_overlays_ts = now
            self.active_tracks = track_snapshot

            dt = max(1e-4, time.perf_counter() - t_last)
            t_last = time.perf_counter()
            inst_fps = 1.0 / dt
            ai_fps_smooth = inst_fps if ai_fps_smooth == 0 else (0.75 * ai_fps_smooth + 0.25 * inst_fps)
            self.ai_fps = ai_fps_smooth

            # For HTTP MJPEG streams (which don't run _publish_live_display_frame in reader), still publish directly
            if jpg_pkt is not None:
                self.fps = ai_fps_smooth
                is_rec = self.manual_rec_writer is not None
                hud = draw_live_hud(annotated, ai_fps_smooth, self.source, is_rec, len(self.events))
                self._publish_hud_frame(hud)
                if events:
                    self._handle_violation_events(hud, events, packets, track_snapshot, ai_fps_smooth)
            elif events:
                is_rec = self.manual_rec_writer is not None
                hud = draw_live_hud(annotated, self.fps or ai_fps_smooth, self.source, is_rec, len(self.events))
                self._handle_violation_events(hud, events, packets, track_snapshot, self.fps or ai_fps_smooth)

    def _file_inference_loop(self):
        """Play local phone/test video files at real-time camera pacing (with optional seamless looping)."""
        fps_smooth = 0.0
        while not self.stop_event.is_set():
            cap, used = self._open_capture()
            if cap is None:
                self.connected = False
                self.connection_msg = f"Video açılamadı: {self.source}"
                self._publish_placeholder("VIDEO ACILAMADI", f"Dosya bulunamadi: {self.source}")
                time.sleep(2.0)
                continue

            src_fps = cap.get(cv2.CAP_PROP_FPS)
            src_fps = src_fps if src_fps and 2.0 <= src_fps <= 120.0 else 25.0
            self.source_fps = src_fps
            self.connected = True
            self.connection_msg = f"Video Akışı ({os.path.basename(used)})"

            frame_idx = 0
            target_step = (1.0 / src_fps) * self.stride
            next_tick = time.perf_counter()

            # Process first already-read frame too
            with self.raw_lock:
                first_fr = self.latest_raw_frame.copy() if self.latest_raw_frame is not None else None

            while not self.stop_event.is_set():
                if first_fr is not None:
                    fr = first_fr
                    first_fr = None
                else:
                    ok, fr = cap.read()
                    if not ok or fr is None:
                        break

                frame_idx += 1
                if self.stride > 1 and (frame_idx - 1) % self.stride != 0:
                    continue

                t0 = time.perf_counter()
                self._process_and_publish(fr, now=time.time(), fps_display=fps_smooth)
                elapsed = time.perf_counter() - t0

                if self.realtime_file:
                    next_tick += target_step
                    sleep_s = next_tick - time.perf_counter()
                    if sleep_s > 0:
                        time.sleep(sleep_s)
                    elif sleep_s < -0.5:
                        next_tick = time.perf_counter()

                total_dt = max(1e-4, time.perf_counter() - t0)
                inst_fps = 1.0 / total_dt
                fps_smooth = inst_fps if fps_smooth == 0 else (0.8 * fps_smooth + 0.2 * inst_fps)
                self.fps = fps_smooth

            cap.release()
            if not self.loop_file:
                self.running = False
                self.connected = False
                self.connection_msg = "Video tamamlandı"
                break
            self.reset_tracker()

    def _publish_hud_frame(self, hud: np.ndarray) -> None:
        # Canlı AI görüntüsünü arka planda MediaMTX RTSP -> WebRTC (<500ms) / LL-HLS akışına aktar
        if self.rtsp_bridge is not None:
            self.rtsp_bridge.push_frame(hud)
        ok_jpg, buf = cv2.imencode(".jpg", hud, [cv2.IMWRITE_JPEG_QUALITY, 74])
        if ok_jpg:
            with self.jpeg_cond:
                self.latest_jpeg = buf.tobytes()
                self.latest_jpeg_seq += 1
                self.jpeg_cond.notify_all()
            loop = self.ws_loop
            if loop is not None and self.jpeg_async_waiters:
                def _wake_waiters():
                    for w in list(self.jpeg_async_waiters):
                        w.set()
                try:
                    loop.call_soon_threadsafe(_wake_waiters)
                except RuntimeError:
                    pass

        # Rolling pre-event buffer & active recordings (paced <= ~18 FPS so H.264 encode never stutters stream)
        t_wall = time.time()
        with self.rec_lock:
            if (t_wall - self.last_rec_write_t) >= 0.055:
                self.last_rec_write_t = t_wall
                self.ring_buffer.append(hud)

                if self.manual_rec_writer is not None:
                    write_even_frame(self.manual_rec_writer, hud, self.manual_rec_size)

                if self.auto_clip_writer is not None:
                    if t_wall <= self.auto_clip_until:
                        write_even_frame(self.auto_clip_writer, hud, self.auto_clip_size)
                    else:
                        self._finalize_auto_clip()

    def _publish_live_display_frame(self, raw_frame: np.ndarray, fps_display: float) -> None:
        fh, fw = raw_frame.shape[:2]
        max_w = max(640, int(getattr(self.engine, "imgsz", 640)))
        if fw > max_w:
            nh = max(2, int(fh * (float(max_w) / fw)))
            nh -= nh % 2
            disp = cv2.resize(raw_frame, (max_w, nh), interpolation=cv2.INTER_LINEAR)
        else:
            disp = raw_frame.copy()

        now = time.time()
        with self.overlay_lock:
            overlays = self.latest_overlays if (now - self.latest_overlays_ts) <= 2.5 else []
        if overlays:
            GokboruEngine.draw_overlays(disp, overlays)

        is_rec = self.manual_rec_writer is not None
        hud = draw_live_hud(disp, fps_display, self.source, is_rec, len(self.events))
        self._publish_hud_frame(hud)

    def _handle_violation_events(
        self,
        hud: np.ndarray,
        events: List[Any],
        packets: List[Dict[str, Any]],
        track_snapshot: List[Dict[str, Any]],
        fps_display: float,
    ) -> None:
        # Handle new violation alerts
        for idx_ev, (tid, cig_info, raw_alert_path) in enumerate(events):
            ts_slug = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
            snap_name = f"violation_{ts_slug}_id{tid}.jpg"
            snap_path = os.path.join(ALERTS_IMG_DIR, snap_name)
            cv2.imwrite(snap_path, hud, [cv2.IMWRITE_JPEG_QUALITY, 92])
            if os.path.exists(raw_alert_path) and os.path.abspath(raw_alert_path) != os.path.abspath(snap_path):
                try:
                    os.remove(raw_alert_path)
                except OSError:
                    pass

            pkt = packets[idx_ev] if idx_ev < len(packets) else {}
            person_snap_url = None
            tg_json_url = None
            raw_crop = pkt.get("person_crop_image")
            if raw_crop and os.path.exists(raw_crop):
                person_snap_name = f"violation_{ts_slug}_id{tid}_person.jpg"
                person_snap_path = os.path.join(ALERTS_IMG_DIR, person_snap_name)
                os.replace(raw_crop, person_snap_path)
                person_snap_url = f"/media/alerts/{person_snap_name}"
                pkt["person_crop_image"] = person_snap_path

            raw_tg = pkt.get("telegram_json")
            if raw_tg and os.path.exists(raw_tg):
                tg_json_name = f"violation_{ts_slug}_id{tid}_telegram.json"
                tg_json_path = os.path.join(ALERTS_IMG_DIR, tg_json_name)
                pkt["full_image"] = snap_path
                with open(tg_json_path, "w", encoding="utf-8") as jf:
                    json.dump(pkt, jf, ensure_ascii=False, indent=2)
                if os.path.abspath(raw_tg) != os.path.abspath(tg_json_path):
                    try:
                        os.remove(raw_tg)
                    except OSError:
                        pass
                tg_json_url = f"/media/alerts/{tg_json_name}"

            alert_id = f"alert_{ts_slug}_{tid}"
            ev = {
                "id": alert_id,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "track_id": tid,
                "conf": round(float(cig_info[4]), 3),
                "y_rel": round(float(cig_info[5]), 3),
                "crowd_person_count": pkt.get("crowd_person_count", len(track_snapshot)),
                "source": self.source,
                "snapshot_url": f"/media/alerts/{snap_name}",
                "person_crop_url": person_snap_url,
                "telegram_json_url": tg_json_url,
                "telegram_caption": pkt.get("telegram_caption", ""),
                "clip_url": None,
                "status": "CONFIRMED",  # CONFIRMED | DISPATCHED | FALSE_POSITIVE
            }
            self.events.insert(0, ev)
            self._save_json(EVENTS_JSON, self.events[:200])
            self._persist_violation_to_db(ev)
            self.broadcast_ws({"type": "violation", "event": ev})

            # Start pre/post violation H.264 clip if none active
            with self.rec_lock:
                if self.auto_clip_writer is None:
                    clip_name = f"clip_{ts_slug}_id{tid}.mp4"
                    clip_path = os.path.join(CLIPS_DIR, clip_name)
                    h, w = hud.shape[:2]
                    clip_fps = min(20.0, max(10.0, fps_display if fps_display > 5 else 15.0))
                    wr, sz = open_browser_mp4_writer(clip_path, clip_fps, w, h)
                    if wr.isOpened():
                        for buffered in list(self.ring_buffer):
                            write_even_frame(wr, buffered, sz)
                        self.auto_clip_writer = wr
                        self.auto_clip_size = sz
                        self.auto_clip_until = time.time() + 5.0
                        self.auto_clip_alert_id = alert_id
                        self.auto_clip_filename = clip_name
                    else:
                        wr.release()

    def _process_and_publish(self, frame: np.ndarray, now: float, fps_display: float) -> np.ndarray:
        fh, fw = frame.shape[:2]
        max_w = max(640, int(getattr(self.engine, "imgsz", 640)))
        if fw > max_w:
            nh = max(2, int(fh * (float(max_w) / fw)))
            nh -= nh % 2
            frame = cv2.resize(frame, (max_w, nh), interpolation=cv2.INTER_LINEAR)

        with self.engine_lock:
            annotated, events = self.engine.process_frame(frame, now=now, source_name=self.source)
            packets = list(self.engine.last_violation_packets)
            track_snapshot = [
                {
                    "track_id": k,
                    "state": v.state,
                    "frames": v.consecutive_frames,
                    "threshold": self.engine.consecutive_threshold,
                }
                for k, v in self.engine.tracks.items()
            ]
        self.active_tracks = track_snapshot

        is_rec = self.manual_rec_writer is not None
        hud = draw_live_hud(annotated, fps_display, self.source, is_rec, len(self.events))
        self._publish_hud_frame(hud)
        if events:
            self._handle_violation_events(hud, events, packets, track_snapshot, fps_display)
        return hud

    def _finalize_auto_clip(self):
        if self.auto_clip_writer is None:
            return
        wr = self.auto_clip_writer
        alert_id = self.auto_clip_alert_id
        fname = self.auto_clip_filename
        self.auto_clip_writer = None
        self.auto_clip_alert_id = None
        self.auto_clip_filename = None
        wr.release()

        if fname:
            clip_path = os.path.join(CLIPS_DIR, fname)
            if os.path.exists(clip_path) and os.path.getsize(clip_path) > 1024:
                clip_url = f"/media/clips/{fname}"
                for ev in self.events:
                    if ev["id"] == alert_id:
                        ev["clip_url"] = clip_url
                        break
                self._save_json(EVENTS_JSON, self.events[:200])
                self._sync_clip_to_db(alert_id, clip_url)
                rec = {
                    "id": f"rec_{fname}",
                    "filename": fname,
                    "title": f"Otomatik İhlal Kaydı ({alert_id})",
                    "kind": "VIOLATION",
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "source": self.source,
                    "size_mb": round(os.path.getsize(clip_path) / (1024 * 1024), 2),
                    "url": clip_url,
                }
                self.clips.insert(0, rec)
                self._save_json(CLIPS_JSON, self.clips[:200])
                self.broadcast_ws({"type": "clip_ready", "alert_id": alert_id, "clip_url": clip_url, "recording": rec})

    def start_manual_recording(self) -> Dict[str, Any]:
        if self.manual_rec_writer is not None:
            return {"recording": True, "filename": self.manual_rec_filename}

        with self.jpeg_cond:
            jpg = self.latest_jpeg
        if jpg is not None:
            arr = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)
            h, w = arr.shape[:2]
        else:
            h, w = 480, 640

        ts_slug = datetime.now().strftime("%Y%m%d_%H%M%S")
        fname = f"manual_{ts_slug}.mp4"
        out_p = os.path.join(CLIPS_DIR, fname)
        rec_fps = min(25.0, max(10.0, self.fps if self.fps > 5 else 15.0))
        wr, sz = open_browser_mp4_writer(out_p, rec_fps, w, h)
        if not wr.isOpened():
            wr.release()
            raise RuntimeError("VideoWriter başlatılamadı.")
        self.manual_rec_writer = wr
        self.manual_rec_size = sz
        self.manual_rec_filename = fname
        self.manual_rec_started_at = time.time()
        return {"recording": True, "filename": fname}

    def stop_manual_recording(self) -> Optional[Dict[str, Any]]:
        if self.manual_rec_writer is None:
            return None
        wr = self.manual_rec_writer
        fname = self.manual_rec_filename
        started = self.manual_rec_started_at or time.time()
        self.manual_rec_writer = None
        self.manual_rec_filename = None
        self.manual_rec_started_at = None
        wr.release()

        if fname:
            clip_path = os.path.join(CLIPS_DIR, fname)
            if os.path.exists(clip_path) and os.path.getsize(clip_path) > 512:
                rec = {
                    "id": f"rec_{fname}",
                    "filename": fname,
                    "title": f"Canlı Sunum Kaydı ({int(max(1, time.time() - started))}sn)",
                    "kind": "MANUAL",
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "source": self.source,
                    "size_mb": round(os.path.getsize(clip_path) / (1024 * 1024), 2),
                    "url": f"/media/clips/{fname}",
                }
                self.clips.insert(0, rec)
                self._save_json(CLIPS_JSON, self.clips[:200])
                self.broadcast_ws({"type": "recording_saved", "recording": rec})
                return rec
        return None

    def _publish_placeholder(self, title: str, subtitle: str):
        canvas = np.zeros((420, 760, 3), dtype=np.uint8)
        canvas[:] = (18, 24, 38)
        cv2.rectangle(canvas, (16, 16), (744, 404), (0, 180, 220), 2)
        cv2.putText(canvas, "GOKBORU AI // CANLI YAYIN MOTORU", (40, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (0, 229, 255), 2)
        cv2.putText(canvas, title, (40, 185), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
        cv2.putText(canvas, subtitle[:75], (40, 235), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (165, 185, 210), 1)
        ok, buf = cv2.imencode(".jpg", canvas, [cv2.IMWRITE_JPEG_QUALITY, 80])
        if ok:
            with self.jpeg_cond:
                self.latest_jpeg = buf.tobytes()
                self.latest_jpeg_seq += 1
                self.jpeg_cond.notify_all()

    def process_uploaded_video(self, video_path: str, orig_name: str, stride: int = 2) -> Dict[str, Any]:
        """Run offline-fast detection on an uploaded phone recording and save playable H.264 result clip."""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise RuntimeError("Yüklenen video açılamadı.")
        src_fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        # Scale overly huge 4K mobile clips to max 960px wide so browser playback + inference stay snappy
        scale = min(1.0, 960.0 / max(1, w))
        ow, oh = int(w * scale), int(h * scale)

        ts_slug = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_name = f"phone_{ts_slug}.mp4"
        out_path = os.path.join(CLIPS_DIR, out_name)
        out_fps = max(8.0, min(30.0, src_fps / max(1, stride)))
        wr, sz = open_browser_mp4_writer(out_path, out_fps, ow, oh)

        temp_engine = self.engine
        self.reset_tracker()
        f_idx = 0
        alarms = 0
        try:
            while True:
                ok, fr = cap.read()
                if not ok:
                    break
                f_idx += 1
                if stride > 1 and (f_idx - 1) % stride != 0:
                    continue
                if scale < 0.99:
                    fr = cv2.resize(fr, (ow, oh))
                sim_now = f_idx / src_fps
                with self.engine_lock:
                    ann, events = temp_engine.process_frame(fr, now=sim_now, source_name=orig_name)
                    packets = list(temp_engine.last_violation_packets)
                    crowd_cnt = len(temp_engine.tracks)
                hud = draw_live_hud(ann, out_fps, orig_name, True, alarms)
                if wr.isOpened():
                    write_even_frame(wr, hud, sz)

                for idx_ev, (tid, cig_info, raw_alert_path) in enumerate(events):
                    alarms += 1
                    snap_name = f"upload_{ts_slug}_f{f_idx}_id{tid}.jpg"
                    snap_path = os.path.join(ALERTS_IMG_DIR, snap_name)
                    cv2.imwrite(snap_path, hud, [cv2.IMWRITE_JPEG_QUALITY, 92])
                    if os.path.exists(raw_alert_path) and os.path.abspath(raw_alert_path) != os.path.abspath(snap_path):
                        try:
                            os.remove(raw_alert_path)
                        except OSError:
                            pass

                    pkt = packets[idx_ev] if idx_ev < len(packets) else {}
                    person_snap_url = None
                    tg_json_url = None
                    raw_crop = pkt.get("person_crop_image")
                    if raw_crop and os.path.exists(raw_crop):
                        person_snap_name = f"upload_{ts_slug}_f{f_idx}_id{tid}_person.jpg"
                        person_snap_path = os.path.join(ALERTS_IMG_DIR, person_snap_name)
                        os.replace(raw_crop, person_snap_path)
                        person_snap_url = f"/media/alerts/{person_snap_name}"
                        pkt["person_crop_image"] = person_snap_path

                    raw_tg = pkt.get("telegram_json")
                    if raw_tg and os.path.exists(raw_tg):
                        tg_json_name = f"upload_{ts_slug}_f{f_idx}_id{tid}_telegram.json"
                        tg_json_path = os.path.join(ALERTS_IMG_DIR, tg_json_name)
                        pkt["full_image"] = snap_path
                        with open(tg_json_path, "w", encoding="utf-8") as jf:
                            json.dump(pkt, jf, ensure_ascii=False, indent=2)
                        if os.path.abspath(raw_tg) != os.path.abspath(tg_json_path):
                            try:
                                os.remove(raw_tg)
                            except OSError:
                                pass
                        tg_json_url = f"/media/alerts/{tg_json_name}"

                    ev = {
                        "id": f"alert_{ts_slug}_{f_idx}_{tid}",
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "track_id": tid,
                        "conf": round(float(cig_info[4]), 3),
                        "y_rel": round(float(cig_info[5]), 3),
                        "crowd_person_count": pkt.get("crowd_person_count", max(1, crowd_cnt)),
                        "source": f"Telefon Kaydı ({orig_name})",
                        "snapshot_url": f"/media/alerts/{snap_name}",
                        "person_crop_url": person_snap_url,
                        "telegram_json_url": tg_json_url,
                        "telegram_caption": pkt.get("telegram_caption", ""),
                        "clip_url": f"/media/clips/{out_name}",
                        "status": "CONFIRMED",
                    }
                    self.events.insert(0, ev)
                    self._persist_violation_to_db(ev)
                    self.broadcast_ws({"type": "violation", "event": ev})
        finally:
            cap.release()
            wr.release()
            self.reset_tracker()

        self._save_json(EVENTS_JSON, self.events[:200])
        rec = {
            "id": f"rec_{out_name}",
            "filename": out_name,
            "title": f"Telefon Kaydı Analizi: {orig_name} ({alarms} İhlal)",
            "kind": "UPLOADED",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source": orig_name,
            "size_mb": round(os.path.getsize(out_path) / (1024 * 1024), 2) if os.path.exists(out_path) else 0,
            "url": f"/media/clips/{out_name}",
        }
        self.clips.insert(0, rec)
        self._save_json(CLIPS_JSON, self.clips[:200])
        self.broadcast_ws({"type": "recording_saved", "recording": rec})
        return rec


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


def create_app(system: GokboruLiveSystem, port: int = 8000) -> FastAPI:
    # 1. PostgreSQL / SQLAlchemy veritabanı tablolarını ve seed verilerini hazırla
    try:
        from backend.app.database import init_db
        init_db()
    except Exception as e:
        print(f"[BILGI] Veritabanı başlatma durumu: {e}")

    # 2. Bildirim kuyruğu ve Telegram etkileşimli dinleyici referansları
    try:
        from backend.queue.memory_queue import memory_queue
    except Exception:
        memory_queue = None

    try:
        from backend.notifications.telegram_service import telegram_service
    except Exception:
        telegram_service = None

    try:
        from streaming.stream_publisher import MediaMTXServerManager, LiveFrameRTSPBridge
    except Exception:
        MediaMTXServerManager = None
        LiveFrameRTSPBridge = None

    tags_metadata = [
        {"name": "Kameralar (CCTV & RTSP Yönetimi)", "description": "Güvenlik kameralarının yönetimi ve MediaMTX WebRTC/HLS akış anahtarları (İP 3.1 & 3.2)."},
        {"name": "İhlaller (Sigara & Tütün Tespiti)", "description": "YOLO11 ile doğrulanmış tütün ihlallerinin PostgreSQL üzerinde filtrelenmesi ve durum güncellemesi (İP 3.1 & 3.5)."},
        {"name": "Bildirimler (Telegram & FCM & WebSocket)", "description": "Telegram Bot API, Firebase Cloud Messaging (FCM) ve Celery bildirim günlükleri (İP 4.1 - 4.5)."},
        {"name": "Canlı Akış & MediaMTX (WebRTC / HLS / RTSP)", "description": "RTSP yayınlarının <500 ms ultra düşük gecikmeli WebRTC ve HLS formatlarına çevrilmesi (İP 3.3)."},
        {"name": "Kimlik Doğrulama & Yetkilendirme (Auth)", "description": "Operatör girişi ve JWT token yönetimi."},
        {"name": "Kullanıcılar & Mobil Cihazlar", "description": "Sistem operatörleri ve mobil FCM token yönetimi."},
        {"name": "GÖKBÖRÜ Web & Mobil Yönetim Konsolu (Legacy Uyum)", "description": "Mevcut Web ve Mobil paneller ile tam uyumlu canlı telemetri ve yönetim uç noktaları."}
    ]

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        system._ensure_db_initialized()
        system.ws_loop = asyncio.get_running_loop()

        # Bildirim kuyruğunu başlat
        if memory_queue is not None:
            await memory_queue.start()

        # MediaMTX canlı akış sunucusunu (RTSP -> WebRTC / HLS) ve FFmpeg köprüsünü başlat
        if MediaMTXServerManager is not None:
            try:
                system.mediamtx_manager = MediaMTXServerManager()
                if system.mediamtx_manager.start():
                    if LiveFrameRTSPBridge is not None:
                        system.rtsp_bridge = LiveFrameRTSPBridge(rtsp_url="rtsp://127.0.0.1:8554/cam1", target_fps=15)
                        system.rtsp_bridge.start()
            except Exception as exc:
                print(f"[UYARI] MediaMTX başlatılamadı: {exc}")

        # Telegram buton tıklamaları (Doğrula / Yanlış Alarm) ve /durum komutu dinleyicisi
        if telegram_service is not None and telegram_service.enabled:
            await telegram_service.start_polling(
                on_flag_callback=lambda aid, st: system.flag_violation_status(aid, st) is not None,
                status_provider=lambda: {
                    "ai_backend": getattr(system.engine, "backend_label", "YOLO11"),
                    "fps": round(system.fps, 1),
                    "total_alarms": len(system.events),
                    "mediamtx_online": bool(system.mediamtx_manager and system.mediamtx_manager.is_running()),
                },
            )

        async def telemetry_broadcaster():
            while True:
                await asyncio.sleep(0.5)
                if system.ws_clients:
                    system.broadcast_ws(
                        {
                            "type": "telemetry",
                            "connected": system.connected,
                            "running": system.running,
                            "source": system.source,
                            "connection_msg": system.connection_msg,
                            "fps": round(system.fps, 1),
                            "is_recording": system.manual_rec_writer is not None,
                            "active_tracks": system.active_tracks,
                            "total_alarms": len(system.events),
                            "total_clips": len(system.clips),
                            "cig_conf": system.engine.cig_conf,
                            "consec": system.engine.consecutive_threshold,
                        }
                    )

        bg_task = asyncio.create_task(telemetry_broadcaster())
        if not system.running:
            system.start_stream()
        try:
            yield
        finally:
            bg_task.cancel()
            if telegram_service is not None:
                await telegram_service.stop_polling()
            if memory_queue is not None:
                await memory_queue.stop()
            if system.rtsp_bridge is not None:
                system.rtsp_bridge.stop()
            if system.mediamtx_manager is not None:
                system.mediamtx_manager.stop()
            system.stop_stream()

    app = FastAPI(
        title="GÖKBÖRÜ AI — Tütün Tespiti & Erken Uyarı Sistemi API",
        version="2.4.0",
        description=(
            "**GÖKBÖRÜ** — Gerçek Zamanlı Tütün Kullanımı Tespiti ve Erken Uyarı Sistemi Merkezi RESTful Backend Mimarisi.\n\n"
            "* **Geliştirici:** Melih Başaran (İP 3 & İP 4 Sorumlusu)\n"
            "* **Kalıcı Veritabanı:** PostgreSQL 16 + SQLAlchemy ORM (`kameralar`, `ihlaller`, `bildirim_loglari`, `kullanicilar`)\n"
            "* **Düşük Gecikmeli Canlı Medya:** MediaMTX / go2rtc (RTSP -> WebRTC WHEP <500 ms & Low-Latency HLS)\n"
            "* **Model Çıkarım Hızlandırma:** TensorRT FP16 (best.onnx @ 800x800)\n"
            "* **Çok Kanallı Bildirim & Kuyruk:** Telegram Bot API (Fotoğraf + Aksiyon Butonları) + Firebase FCM + Redis / Celery Retry"
        ),
        openapi_tags=tags_metadata,
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.mount("/media/alerts", StaticFiles(directory=ALERTS_IMG_DIR), name="alerts_media")
    app.mount("/media/clips", StaticFiles(directory=CLIPS_DIR), name="clips_media")
    streaming_dir = os.path.join(BASE_DIR, "streaming")
    if os.path.isdir(streaming_dir):
        app.mount("/streaming", StaticFiles(directory=streaming_dir), name="streaming_static")
    web_dist_assets = os.path.join(WEB_DIR, "dist", "assets")
    if os.path.isdir(web_dist_assets):
        app.mount("/assets", StaticFiles(directory=web_dist_assets), name="web_dist_assets")

    # Modüler v1 Router'larını FastAPI uygulamasına dahil et
    try:
        from backend.app.routers import cameras, violations, notifications, users, auth, stream as stream_router
        app.include_router(cameras.router, prefix="/api/v1")
        app.include_router(violations.router, prefix="/api/v1")
        app.include_router(notifications.router, prefix="/api/v1")
        app.include_router(stream_router.router, prefix="/api/v1")
        app.include_router(users.router, prefix="/api/v1")
        app.include_router(auth.router, prefix="/api/v1")
    except Exception as e:
        print(f"[BILGI] Modüler v1 router dahil etme: {e}")

    @app.get("/", response_class=HTMLResponse)
    async def index_page():
        dist_index = os.path.join(WEB_DIR, "dist", "index.html")
        target = dist_index if os.path.exists(dist_index) else os.path.join(WEB_DIR, "index.html")
        with open(target, "r", encoding="utf-8") as f:
            return f.read()

    @app.get("/mobile", response_class=HTMLResponse)
    async def mobile_page():
        with open(os.path.join(WEB_DIR, "mobile.html"), "r", encoding="utf-8") as f:
            return f.read()

    @app.get("/stream")
    async def mjpeg_stream(request: Request):
        async def frame_generator():
            waiter = asyncio.Event()
            system.jpeg_async_waiters.add(waiter)
            last_seq = -1
            last_sent_t = 0.0
            try:
                while True:
                    if await request.is_disconnected():
                        break
                    seq = system.latest_jpeg_seq
                    if seq == last_seq:
                        waiter.clear()
                        if system.latest_jpeg_seq == last_seq:
                            try:
                                await asyncio.wait_for(waiter.wait(), timeout=1.0)
                            except asyncio.TimeoutError:
                                pass
                        seq = system.latest_jpeg_seq
                    jpg = system.latest_jpeg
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
                system.jpeg_async_waiters.discard(waiter)

        return StreamingResponse(
            frame_generator(),
            media_type="multipart/x-mixed-replace; boundary=frame",
            headers={
                "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
                "Pragma": "no-cache",
                "X-Accel-Buffering": "no",
            },
        )

    @app.get("/stream/webcam")
    async def webcam_mjpeg_stream(request: Request):
        return await mjpeg_stream(request)

    @app.websocket("/ws")
    async def ws_endpoint(websocket: WebSocket):
        await websocket.accept()
        system.ws_clients.add(websocket)
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            system.ws_clients.discard(websocket)
        except Exception:
            system.ws_clients.discard(websocket)

    @app.get("/api/snapshot.jpg")
    def api_latest_snapshot():
        if system.latest_jpeg is None:
            raise HTTPException(status_code=503, detail="Henüz canlı kare hazır değil.")
        from fastapi.responses import Response
        return Response(
            content=system.latest_jpeg,
            media_type="image/jpeg",
            headers={"Cache-Control": "no-store, no-cache, must-revalidate, max-age=0"},
        )

    @app.get("/api/status")
    def api_status():
        ips = get_lan_ips()
        presets = [
            {"label": os.path.basename(p), "value": f"test_videos/{os.path.basename(p)}"}
            for p in sorted(glob.glob(os.path.join(TEST_VIDEOS_DIR, "*.mp4")))
            if "_annotated" not in p
        ]
        return {
            "connected": system.connected,
            "running": system.running,
            "source": system.source,
            "stride": system.stride,
            "loop": system.loop_file,
            "realtime": system.realtime_file,
            "connection_msg": system.connection_msg,
            "fps": round(system.fps, 1),
            "is_recording": system.manual_rec_writer is not None,
            "active_tracks": system.active_tracks,
            "total_alarms": len(system.events),
            "total_clips": len(system.clips),
            "cig_conf": system.engine.cig_conf,
            "consec": system.engine.consecutive_threshold,
            "lan_urls": [f"http://{ip}:{port}" for ip in ips],
            "mobile_urls": [f"http://{ip}:{port}/mobile" for ip in ips],
            "preset_videos": presets,
            "mediamtx_webrtc": "http://localhost:8889/cam1/whep",
            "mediamtx_hls": "http://localhost:8888/cam1/index.m3u8",
            "mediamtx_online": bool(system.mediamtx_manager and system.mediamtx_manager.is_running()),
            "ai_backend": getattr(system.engine, "backend_label", "YOLO11"),
            "is_tensorrt": bool(getattr(system.engine, "is_tensorrt", False)),
            "telegram_enabled": bool(telegram_service and telegram_service.enabled),
            "swagger_docs": f"http://localhost:{port}/docs",
            "database": "PostgreSQL / SQLAlchemy ORM (Aktif)",
        }

    @app.post("/api/source")
    def api_switch_source(req: SourceReq):
        system.start_stream(source=req.source, stride=req.stride, loop_file=req.loop, realtime_file=req.realtime)
        return {"ok": True, "source": system.source}

    @app.post("/api/stop")
    def api_stop_stream():
        system.stop_stream()
        return {"ok": True}

    @app.post("/api/config")
    def api_update_config(req: ConfigReq):
        with system.engine_lock:
            system.engine.cig_conf = max(0.15, min(0.90, float(req.cig_conf)))
            system.engine.consecutive_threshold = max(1, min(30, int(req.consec)))
        return {"ok": True, "cig_conf": system.engine.cig_conf, "consec": system.engine.consecutive_threshold}

    @app.post("/api/record/start")
    def api_rec_start():
        return system.start_manual_recording()

    @app.post("/api/record/stop")
    def api_rec_stop():
        rec = system.stop_manual_recording()
        return {"recording": False, "clip": rec}

    @app.get("/api/violations")
    def api_violations(page: int = 1, limit: Optional[int] = None):
        events_list = system.events
        try:
            from backend.app.database import SessionLocal
            from backend.app.models import Violation
            with SessionLocal() as db:
                v_list = db.query(Violation).order_by(Violation.timestamp.desc()).limit(200).all()
                if v_list:
                    events_list = [
                        {
                            "id": v.id,
                            "timestamp": v.timestamp.strftime("%Y-%m-%d %H:%M:%S") if isinstance(v.timestamp, datetime) else str(v.timestamp),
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
                            "status": v.status,
                            "operator_notes": getattr(v, "operator_notes", None),
                        }
                        for v in v_list
                    ]
        except Exception:
            pass
        if limit is not None and limit > 0:
            safe_page = max(1, page)
            safe_limit = min(200, max(1, limit))
            start = (safe_page - 1) * safe_limit
            items = events_list[start : start + safe_limit]
            return {"events": items, "total": len(events_list), "page": safe_page}
        return {"events": events_list, "total": len(events_list), "page": 1}

    @app.post("/api/violations/{alert_id}/flag")
    @app.post("/api/violations/{alert_id}/status")
    def api_flag_violation(alert_id: str, req: FlagReq):
        target_status = normalize_flag_status(req.status)
        if target_status not in {"CONFIRMED", "DISPATCHED", "FALSE_POSITIVE"}:
            raise HTTPException(status_code=400, detail="Geçersiz durum değeri.")
        updated = system.flag_violation_status(alert_id, target_status, operator_notes=req.operator_notes)
        if updated:
            return {"ok": True, "event": updated}
        raise HTTPException(status_code=404, detail="İhlal bulunamadı")

    @app.get("/api/recordings")
    def api_recordings():
        return {"recordings": system.clips}

    @app.post("/api/upload-video")
    async def api_upload_video(request: Request, filename: str = "telefon_kaydi.mp4", stride: int = 2):
        safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", os.path.basename(filename)) or "telefon_kaydi.mp4"
        raw_path = os.path.join(UPLOADS_DIR, f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{safe_name}")
        with open(raw_path, "wb") as f:
            async for chunk in request.stream():
                f.write(chunk)
        if os.path.getsize(raw_path) < 1024:
            raise HTTPException(status_code=400, detail="Boş veya geçersiz video dosyası")
        rec = await asyncio.to_thread(system.process_uploaded_video, raw_path, safe_name, max(1, min(4, stride)))
        return {"ok": True, "recording": rec}

    @app.post("/api/clear-history")
    def api_clear_history():
        system.events.clear()
        system.clips.clear()
        system._save_json(EVENTS_JSON, [])
        system._save_json(CLIPS_JSON, [])
        system._clear_db_violations()
        return {"ok": True}

    return app


def main():
    parser = argparse.ArgumentParser(description="GÖKBÖRÜ Web & Mobil Canlı İzleme ve Kayıt Paneli")
    parser.add_argument("--source", type=str, default="test_videos/walk_night_sidewalk_32s.mp4", help="Başlangıç kaynağı: IP Webcam URL (http://.../video), RTSP, 0 veya video dosyası")
    parser.add_argument("--weights", type=str, default="runs/detect/stage5_video_ir/weights/best.pt", help="Eğitilmiş model")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Sunucu dinleme adresi")
    parser.add_argument("--port", type=int, default=8000, help="Sunucu portu")
    parser.add_argument("--cig-conf", type=float, default=0.35, help="Başlangıç sigara güven eşiği")
    parser.add_argument("--consec", type=int, default=10, help="Başlangıç ardışık kare eşiği")
    parser.add_argument("--imgsz", type=int, default=640, help="Canlı panel çıkarım çözünürlüğü (640 hızlı / 800 yüksek detay)")
    args = parser.parse_args()

    ips = get_lan_ips()
    print("\n" + "=" * 72)
    print("GOKBORU AI — WEB & MOBIL CANLI IZLEME PANELI BASLATILIYOR")
    print("=" * 72)
    print(f"  Bilgisayar (Web Panel) : http://localhost:{args.port}")
    for ip in ips:
        print(f"  Telefon (Mobil Panel)  : http://{ip}:{args.port}/mobile")
        print(f"  Ağ Üzerinden Web Panel : http://{ip}:{args.port}")
    print(f"  Başlangıç Kaynağı      : {args.source}")
    print("=" * 72 + "\n")

    system = GokboruLiveSystem(weights_path=args.weights, initial_source=args.source, cig_conf=args.cig_conf, consec=args.consec, imgsz=args.imgsz)
    app = create_app(system, port=args.port)
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
