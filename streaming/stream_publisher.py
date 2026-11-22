import argparse
import logging
import os
import subprocess
import sys
import time
from typing import Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("gokboru.stream_publisher")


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

        loop_flag = ["-stream_loop", "-1"] if loop else []
        cmd = [
            "ffmpeg",
            "-re",  # Gerçek zamanlı okuma hızı
            *loop_flag,
            "-i", video_path,
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-tune", "zerolatency",
            "-profile:v", "baseline",
            "-b:v", "2000k",
            "-maxrate", "2500k",
            "-bufsize", "500k",
            "-pix_fmt", "yuv420p",
            "-g", "30",  # 1 saniyelik keyframe aralığı (WebRTC için hızlı kilitlenme)
            "-f", "rtsp",
            "-rtsp_transport", "tcp",
            self.mediamtx_rtsp_url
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
