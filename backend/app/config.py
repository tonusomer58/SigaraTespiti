import os
from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    GÖKBÖRÜ Merkezi Sistem Yapılandırması
    Melih Başaran — İP 3 & İP 4
    """
    # Uygulama
    APP_NAME: str = "GÖKBÖRÜ AI — Tütün Tespiti & Erken Uyarı Sistemi"
    APP_VERSION: str = "2.4.0"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = "gokboru_super_secret_jwt_key_change_in_production_2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 gün

    # API Yolu
    API_V1_PREFIX: str = "/api/v1"
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Dizinler
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    RECORDINGS_DIR: str = os.path.join(BASE_DIR, "recordings")
    ALERTS_IMG_DIR: str = os.path.join(RECORDINGS_DIR, "alerts")
    CLIPS_DIR: str = os.path.join(RECORDINGS_DIR, "clips")
    UPLOADS_DIR: str = os.path.join(RECORDINGS_DIR, "uploads")
    WEB_DIR: str = os.path.join(BASE_DIR, "web")
    EVENTS_JSON: str = os.path.join(RECORDINGS_DIR, "events_log.json")
    CLIPS_JSON: str = os.path.join(RECORDINGS_DIR, "clips_log.json")

    # Veritabanı
    # PostgreSQL URL örneği: postgresql://gokboru_user:gokboru_secure_pass_2026@localhost:5432/gokboru_db
    # Varsayılan olarak yerel SQLite fallback ile kesintisiz çalışma sağlanır.
    DATABASE_URL: str = Field(
        default="sqlite:///./recordings/gokboru.db",
        description="PostgreSQL bağlantı dizesi veya yerel SQLite dizesi"
    )
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 5

    # Redis & Celery
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"
    CELERY_TASK_TIMEOUT: int = 30

    # MediaMTX Canlı Akış Sunucusu
    MEDIAMTX_HOST: str = "localhost"
    MEDIAMTX_RTSP_PORT: int = 8554
    MEDIAMTX_HLS_PORT: int = 8888
    MEDIAMTX_WEBRTC_PORT: int = 8889
    MEDIAMTX_API_PORT: int = 9997
    MEDIAMTX_PUBLIC_URL: str = "http://localhost:8889"

    # Telegram Bot
    TELEGRAM_BOT_TOKEN: Optional[str] = "7123456789:AAExampleTelegramBotTokenFromBotFather"
    TELEGRAM_CHAT_ID: Optional[str] = "-1001234567890"
    TELEGRAM_ENABLED: bool = True

    # Firebase Cloud Messaging
    FCM_ENABLED: bool = True
    FCM_SERVER_KEY: Optional[str] = None
    FCM_CREDENTIALS_JSON_PATH: Optional[str] = None
    FCM_DEFAULT_TOPIC: str = "gokboru_security_team"

    # AI Motoru & Model
    AI_WEIGHTS_PATH: str = "runs/detect/stage5_video_ir/weights/best.pt"
    AI_ONNX_PATH: str = "runs/detect/stage5_video_ir/weights/best.onnx"
    AI_ENGINE_PATH: str = "runs/detect/stage5_video_ir/weights/best.engine"
    AI_ENGINE_TYPE: str = "tensorrt_fp16"
    AI_CONF_THRESHOLD: float = 0.35
    AI_CONSEC_THRESHOLD: int = 10
    AI_COOLDOWN_SECONDS: float = 60.0
    AI_Y_REL_MIN: float = -0.05
    AI_Y_REL_MAX: float = 0.85

    # CORS
    CORS_ORIGINS: List[str] = ["*"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()

# Gerekli medya dizinlerinin oluşturulduğundan emin ol
for _p in (settings.RECORDINGS_DIR, settings.ALERTS_IMG_DIR, settings.CLIPS_DIR, settings.UPLOADS_DIR):
    os.makedirs(_p, exist_ok=True)
