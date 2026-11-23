import asyncio
import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.app.config import settings
from backend.app.database import init_db
from backend.queue.memory_queue import memory_queue
from backend.app.routers import cameras, violations, notifications, users, auth, stream, legacy

# Loglama yapılandırması
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("gokboru.api")

tags_metadata = [
    {
        "name": "Kameralar (CCTV & RTSP Yönetimi)",
        "description": "Güvenlik kameralarının (RTSP/IP Webcam) eklenmesi, silinmesi, güncellenmesi ve MediaMTX WebRTC/HLS akış anahtarları yönetimi (İP 3.1 & 3.2)."
    },
    {
        "name": "İhlaller (Sigara & Tütün Tespiti)",
        "description": "YOLO11 ve Göreceli-Y filtresi ile doğrulanmış sigara/tütün ihlallerinin PostgreSQL üzerinde filtrelenmesi, operatör onayı ve durum güncellemesi (İP 3.1 & 3.5)."
    },
    {
        "name": "Bildirimler (Telegram & FCM & WebSocket)",
        "description": "Telegram Bot API (fotoğraflı, konumlu uyarı), Firebase Cloud Messaging (FCM) mobil push bildirimleri ve Celery kuyruk günlükleri (İP 4.1 - 4.5)."
    },
    {
        "name": "Canlı Akış & MediaMTX (WebRTC / HLS / RTSP)",
        "description": "MediaMTX / go2rtc medya sunucusu entegrasyonu ile RTSP yayınlarının <500 ms ultra düşük gecikmeli WebRTC ve HLS formatlarına dönüştürülmesi (İP 3.3)."
    },
    {
        "name": "Kimlik Doğrulama & Yetkilendirme (Auth)",
        "description": "Operatör ve yönetici kullanıcı oturum açma, JWT Bearer belirteci üretimi."
    },
    {
        "name": "Kullanıcılar & Mobil Cihazlar",
        "description": "Sistem operatörleri ve mobil saha personelinin FCM bildirim belirteçlerinin kaydı."
    },
    {
        "name": "GÖKBÖRÜ Web & Mobil Yönetim Konsolu (Legacy Uyum)",
        "description": "Mevcut Web paneli ve Mobil tarayıcı arayüzü ile %100 geriye dönük uyumlu telemetri ve canlı akış uç noktaları."
    }
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("=" * 70)
    logger.info("GÖKBÖRÜ AI — BACKEND & VERİTABANI SERVİSLERİ BAŞLATILIYOR")
    logger.info("=" * 70)

    # 1. Veritabanını ve tabloları başlat
    try:
        init_db()
    except Exception as e:
        logger.error(f"Veritabanı başlatma hatası: {e}")

    # 2. Bellek içi bildirim kuyruğunu başlat (Redis yoksa fallback)
    await memory_queue.start()

    # 3. Telegram etkileşimli buton dinleyicisini başlat
    try:
        from backend.notifications.telegram_service import telegram_service
        if telegram_service.enabled:
            await telegram_service.start_polling()
    except Exception as e:
        logger.warning(f"Telegram dinleyici başlatılamadı: {e}")

    yield

    # Kapanış işlemleri
    logger.info("GÖKBÖRÜ servisleri kapatılıyor...")
    try:
        from backend.notifications.telegram_service import telegram_service
        await telegram_service.stop_polling()
    except Exception:
        pass
    await memory_queue.stop()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "**GÖKBÖRÜ** — Kamusal ve Kapalı Alanlarda Derin Öğrenme Tabanlı Gerçek Zamanlı Tütün Kullanımı Tespiti "
            "ve Erken Uyarı Sistemi Merkezi Backend Mimarisi.\n\n"
            "* **Geliştirici:** Melih Başaran (İP 3 & İP 4 Sorumlusu)\n"
            "* **Veritabanı:** PostgreSQL + SQLAlchemy ORM (`kameralar`, `ihlaller`, `bildirim_loglari`, `kullanicilar`)\n"
            "* **Canlı Akış:** MediaMTX RTSP → WebRTC (WHEP <500ms) & HLS\n"
            "* **Model Çıkarımı:** TensorRT FP16 (best.onnx @ 800x800)\n"
            "* **Bildirim Altyapısı:** Telegram Bot API + Firebase Cloud Messaging (FCM) + Redis / Celery Kuyruğu"
        ),
        openapi_tags=tags_metadata,
        lifespan=lifespan
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Medya statik dizinleri
    app.mount("/media/alerts", StaticFiles(directory=settings.ALERTS_IMG_DIR), name="alerts_media")
    app.mount("/media/clips", StaticFiles(directory=settings.CLIPS_DIR), name="clips_media")

    # React + Tailwind üretim statik dosyaları (İP 5 — Emirhan Koç)
    web_dist_assets = os.path.join(settings.WEB_DIR, "dist", "assets")
    if os.path.isdir(web_dist_assets):
        app.mount("/assets", StaticFiles(directory=web_dist_assets), name="web_dist_assets")

    # Modüler v1 Router'ları
    app.include_router(cameras.router, prefix=settings.API_V1_PREFIX)
    app.include_router(violations.router, prefix=settings.API_V1_PREFIX)
    app.include_router(notifications.router, prefix=settings.API_V1_PREFIX)
    app.include_router(users.router, prefix=settings.API_V1_PREFIX)
    app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
    app.include_router(stream.router, prefix=settings.API_V1_PREFIX)

    # Legacy Web & Mobil Ön Yüz Rotaları (Geriye Dönük %100 Uyum)
    app.include_router(legacy.router)

    return app


app = create_app()
