import argparse
import asyncio
import logging
import os
import sys
import uvicorn

# Proje kök dizinini sys.path'e ekle
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.app.config import settings
from backend.app.main import create_app
from backend.app.routers import legacy
from gokboru_panel import GokboruLiveSystem

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("gokboru.runner")


def main():
    parser = argparse.ArgumentParser(description="GÖKBÖRÜ AI — Modüler Backend, Canlı Akış & Yönetim Paneli")
    parser.add_argument("--source", type=str, default="test_videos/walk_night_sidewalk_32s.mp4", help="Başlangıç kamera/video kaynağı")
    parser.add_argument("--weights", type=str, default="runs/detect/stage5_video_ir/weights/best.pt", help="Model ağırlığı (best.pt / best.onnx)")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Sunucu adresi")
    parser.add_argument("--port", type=int, default=8000, help="Sunucu portu")
    parser.add_argument("--cig-conf", type=float, default=0.35, help="Sigara güven eşiği")
    parser.add_argument("--consec", type=int, default=10, help="Ardışık kare eşiği")
    args = parser.parse_args()

    print("\n" + "=" * 76)
    print("GÖKBÖRÜ AI — MODÜLER BACKEND & POSTGRESQL VERİTABANI SERVİSİ")
    print("Melih Başaran — İP 3 & İP 4")
    print("=" * 76)
    print(f"  Web & Mobil Yönetim Paneli : http://localhost:{args.port}")
    print(f"  Swagger / OpenAPI Dokümanı  : http://localhost:{args.port}/docs")
    print(f"  ReDoc API Dokümanı         : http://localhost:{args.port}/redoc")
    print(f"  MediaMTX WebRTC Portu      : {settings.MEDIAMTX_WEBRTC_PORT} (<500ms)")
    print(f"  MediaMTX HLS Portu         : {settings.MEDIAMTX_HLS_PORT}")
    print(f"  PostgreSQL Veritabanı      : {settings.DATABASE_URL}")
    print(f"  Başlangıç Video Kaynağı    : {args.source}")
    print("=" * 76 + "\n")

    # GokboruLiveSystem'i başlat ve legacy modüle bağla
    system = GokboruLiveSystem(
        weights_path=args.weights,
        initial_source=args.source,
        cig_conf=args.cig_conf,
        consec=args.consec
    )
    legacy.active_system = system

    app = create_app()

    # Web telemetri yayıncısını ekle
    @app.on_event("startup")
    async def start_telemetry():
        system.ws_loop = asyncio.get_running_loop()

        async def telemetry_broadcaster():
            while True:
                await asyncio.sleep(0.5)
                if system.ws_clients:
                    system.broadcast_ws({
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
                    })

        asyncio.create_task(telemetry_broadcaster())
        if not system.running:
            system.start_stream()

    @app.on_event("shutdown")
    def stop_system():
        system.stop_stream()

    uvicorn.run(app, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
