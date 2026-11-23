import argparse
import logging
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
from typing import Optional

import cv2
import numpy as np

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("gokboru.stream_publisher")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def find_ffmpeg_executable() -> Optional[str]:
    """Sistem PATH'inde veya imageio-ffmpeg paketinde FFmpeg yürütülebilir dosyasını bulur."""
    sys_ff = shutil.which("ffmpeg")
    if sys_ff:
        return sys_ff
    try:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and os.path.exists(exe):
            return exe
    except Exception:
        pass
    return None


def find_mediamtx_executable() -> Optional[str]:
    """Yerel streaming/bin/mediamtx.exe veya PATH içindeki mediamtx binary'sini bulur."""
    candidates = [
        os.path.join(BASE_DIR, "streaming", "bin", "mediamtx.exe"),
        os.path.join(BASE_DIR, "streaming", "bin", "mediamtx"),
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return shutil.which("mediamtx")


def _is_port_open(host: str, port: int, timeout: float = 0.4) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


class MediaMTXServerManager:
    """Yerel MediaMTX sunucusunu arka planda otomatik başlatır ve temiz şekilde kapatır."""

    def __init__(self, config_path: Optional[str] = None, api_port: int = 9997, rtsp_port: int = 8554):
        self.config_path = config_path or os.path.join(BASE_DIR, "streaming", "mediamtx.yml")
        self.api_port = api_port
        self.rtsp_port = rtsp_port
        self.process: Optional[subprocess.Popen] = None
        self.started_by_us: bool = False

    def is_running(self) -> bool:
        return _is_port_open("127.0.0.1", self.rtsp_port) and _is_port_open("127.0.0.1", self.api_port)

    def start(self, wait_timeout: float = 5.0) -> bool:
        if self.is_running():
            logger.info("MediaMTX sunucusu zaten çalışıyor (RTSP :%d, API :%d).", self.rtsp_port, self.api_port)
            return True

        exe = find_mediamtx_executable()
        if not exe:
            logger.warning("MediaMTX yürütülebilir dosyası bulunamadı (streaming/bin/mediamtx.exe).")
            return False

        if not os.path.exists(self.config_path):
            logger.warning("MediaMTX yapılandırma dosyası bulunamadı: %s", self.config_path)
            return False

        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        try:
            self.process = subprocess.Popen(
                [exe, self.config_path],
                cwd=BASE_DIR,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=creationflags,
            )
            self.started_by_us = True
        except Exception as exc:
            logger.error("MediaMTX başlatılamadı: %s", exc)
            return False

        deadline = time.time() + wait_timeout
        while time.time() < deadline:
            if self.process.poll() is not None:
                logger.error("MediaMTX beklenmedik şekilde sonlandı (kod: %s).", self.process.returncode)
                self.process = None
                self.started_by_us = False
                return False
            if self.is_running():
                logger.info(
                    "MediaMTX canlı akış sunucusu başlatıldı (RTSP :%d | WebRTC :8889 | HLS :8888 | API :%d).",
                    self.rtsp_port,
                    self.api_port,
                )
                return True
            time.sleep(0.2)

        return self.is_running()

    def stop(self):
        if self.process is not None and self.started_by_us:
            try:
                self.process.terminate()
                self.process.wait(timeout=3.0)
            except Exception:
                try:
                    self.process.kill()
                except Exception:
                    pass
            self.process = None
            self.started_by_us = False
            logger.info("MediaMTX sunucusu kapatıldı.")


class LiveFrameRTSPBridge:
    """
    AI motorunun ürettiği canlı BGR kareleri (bounding box + HUD) ana iş parçacığını
    bloklamadan arka planda FFmpeg ile MediaMTX RTSP'ye (rtsp://127.0.0.1:8554/cam1) aktarır.
    Böylece WebRTC (<500ms) ve LL-HLS yayınları anlık olarak beslenir.
    """

    def __init__(self, rtsp_url: str = "rtsp://127.0.0.1:8554/cam1", target_fps: int = 15):
        self.rtsp_url = rtsp_url
        self.target_fps = max(5, min(30, int(target_fps)))
        self._lock = threading.Lock()
        self._latest_frame: Optional[np.ndarray] = None
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._proc: Optional[subprocess.Popen] = None
        self._current_size: Optional[tuple] = None
        self.active: bool = False

    def start(self):
        if self._thread is not None and self._thread.is_alive():
            return
        if not find_ffmpeg_executable():
            logger.warning("FFmpeg bulunamadı; MediaMTX RTSP canlı köprüsü başlatılamadı.")
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._loop, name="mediamtx-rtsp-bridge", daemon=True)
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        self._close_proc()
        if self._thread is not None and self._thread.is_alive():
            self._thread.join(timeout=3.0)
        self._thread = None
        self.active = False

    def push_frame(self, frame: np.ndarray):
        """Ana AI döngüsünden çağrılır — yalnızca en güncel kareyi saklar (sıfır bloklama)."""
        if frame is None or frame.size == 0:
            return
        with self._lock:
            self._latest_frame = frame

    def _close_proc(self):
        proc = self._proc
        self._proc = None
        self._current_size = None
        self.active = False
        if proc is not None:
            try:
                if proc.stdin:
                    proc.stdin.close()
            except Exception:
                pass
            try:
                proc.terminate()
                proc.wait(timeout=2.0)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass

    def _spawn_ffmpeg(self, width: int, height: int) -> bool:
        self._close_proc()
        ffmpeg_exe = find_ffmpeg_executable()
        if not ffmpeg_exe:
            return False
        if not _is_port_open("127.0.0.1", 8554, timeout=0.4):
            return False

        ew = max(2, width - (width % 2))
        eh = max(2, height - (height % 2))
        cmd = [
            ffmpeg_exe,
            "-loglevel", "error",
            "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-pix_fmt", "bgr24",
            "-s", f"{ew}x{eh}",
            "-r", str(self.target_fps),
            "-i", "pipe:0",
            "-an",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-tune", "zerolatency",
            "-profile:v", "baseline",
            "-pix_fmt", "yuv420p",
            "-b:v", "1800k",
            "-maxrate", "2200k",
            "-bufsize", "450k",
            "-g", str(self.target_fps),
            "-keyint_min", str(self.target_fps),
            "-f", "rtsp",
            "-rtsp_transport", "tcp",
            self.rtsp_url,
        ]
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        try:
            self._proc = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=creationflags,
            )
            self._current_size = (ew, eh)
            self.active = True
            logger.info("Canlı AI -> MediaMTX RTSP köprüsü başlatıldı (%dx%d @ %dfps -> %s)", ew, eh, self.target_fps, self.rtsp_url)
            return True
        except Exception as exc:
            logger.warning("FFmpeg RTSP köprüsü başlatılamadı: %s", exc)
            self._close_proc()
            return False

    def _loop(self):
        interval = 1.0 / float(self.target_fps)
        while not self._stop_event.is_set():
            t0 = time.perf_counter()
            with self._lock:
                frame = self._latest_frame

            if frame is None:
                time.sleep(0.1)
                continue

            fh, fw = frame.shape[:2]
            ew = max(2, fw - (fw % 2))
            eh = max(2, fh - (fh % 2))

            if self._proc is None or self._proc.poll() is not None or self._current_size != (ew, eh):
                if not self._spawn_ffmpeg(ew, eh):
                    time.sleep(1.5)
                    continue

            try:
                out = frame if (fw == ew and fh == eh) else cv2.resize(frame, (ew, eh))
                if self._proc and self._proc.stdin:
                    self._proc.stdin.write(out.tobytes())
                    self._proc.stdin.flush()
            except Exception:
                self._close_proc()
                time.sleep(1.0)
                continue

            sleep_s = interval - (time.perf_counter() - t0)
            if sleep_s > 0:
                time.sleep(sleep_s)

        self._close_proc()


class StreamPublisher:
    """
    Kamera akışlarını (RTSP, HTTP MJPEG, Video dosyası) MediaMTX RTSP sunucusuna
    düşük gecikmeli H.264 video olarak ileten yayın köprüsü.
    Melih Başaran — İP 3.3
    """

    def __init__(self, mediamtx_rtsp_url: str = "rtsp://localhost:8554/cam1"):
        self.mediamtx_rtsp_url = mediamtx_rtsp_url
        self.process: Optional[subprocess.Popen] = None

    def publish_video_file(self, video_path: str, loop: bool = True):
        """Yerel bir MP4 test videosunu sürekli döngüde MediaMTX RTSP akışına yansıtır."""
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video dosyası bulunamadı: {video_path}")

        ffmpeg_exe = find_ffmpeg_executable()
        if not ffmpeg_exe:
            logger.warning("Sistemde FFmpeg bulunamadı. Lütfen FFmpeg veya imageio-ffmpeg kurunuz.")
            return

        loop_flag = ["-stream_loop", "-1"] if loop else []
        cmd = [
            ffmpeg_exe,
            "-re",
            *loop_flag,
            "-i", video_path,
            "-an",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-tune", "zerolatency",
            "-profile:v", "baseline",
            "-b:v", "2000k",
            "-maxrate", "2500k",
            "-bufsize", "500k",
            "-pix_fmt", "yuv420p",
            "-g", "30",
            "-f", "rtsp",
            "-rtsp_transport", "tcp",
            self.mediamtx_rtsp_url,
        ]

        logger.info(f"FFmpeg RTSP yayını başlatılıyor -> {self.mediamtx_rtsp_url}")
        try:
            self.process = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            logger.info("Yayın başarıyla MediaMTX'e aktarılıyor.")
        except FileNotFoundError:
            logger.warning("Sistemde FFmpeg bulunamadı. Lütfen FFmpeg kurunuz veya Docker içinde çalıştırınız.")

    def stop(self):
        if self.process:
            self.process.terminate()
            try:
                self.process.wait(timeout=3.0)
            except subprocess.TimeoutExpired:
                self.process.kill()
            self.process = None
            logger.info("Yayın durduruldu.")


def main():
    parser = argparse.ArgumentParser(description="MediaMTX RTSP Yayın Köprüsü")
    parser.add_argument("--input", type=str, default="test_videos/walk_night_sidewalk_32s.mp4", help="Girdi video dosyası veya kamera")
    parser.add_argument("--stream-key", type=str, default="cam1", help="MediaMTX yayın anahtarı")
    parser.add_argument("--host", type=str, default="localhost", help="MediaMTX adresi")
    parser.add_argument("--port", type=int, default=8554, help="RTSP portu")
    args = parser.parse_args()

    rtsp_target = f"rtsp://{args.host}:{args.port}/{args.stream_key}"
    publisher = StreamPublisher(mediamtx_rtsp_url=rtsp_target)

    print("\n" + "=" * 65)
    print("GÖKBÖRÜ AI — MEDIAMTX YAYIN KÖPRÜSÜ")
    print(f"  Girdi Kaynağı: {args.input}")
    print(f"  Hedef RTSP   : {rtsp_target}")
    print(f"  WebRTC (WHEP): http://{args.host}:8889/{args.stream_key}/whep (<500ms)")
    print(f"  HLS Çıktısı  : http://{args.host}:8888/{args.stream_key}/index.m3u8")
    print("=" * 65 + "\n")

    try:
        publisher.publish_video_file(args.input)
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        publisher.stop()
        print("Yayın sonlandırıldı.")


if __name__ == "__main__":
    main()
