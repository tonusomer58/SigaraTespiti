import json
import logging
import os
from datetime import datetime
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from backend.app.config import settings

logger = logging.getLogger("gokboru.database")

# Veritabanı motoru oluşturma (PostgreSQL veya SQLite fallback)
db_url = settings.DATABASE_URL
connect_args = {}

if db_url.startswith("sqlite"):
    connect_args["check_same_thread"] = False
    engine = create_engine(db_url, connect_args=connect_args)
else:
    # PostgreSQL bağlantısı ve havuz ayarları
    try:
        engine = create_engine(
            db_url,
            pool_size=settings.DB_POOL_SIZE,
            max_overflow=settings.DB_MAX_OVERFLOW,
            pool_pre_ping=True
        )
        # Test connection
        with engine.connect() as conn:
            pass
    except Exception as exc:
        logger.warning(
            f"PostgreSQL bağlantısı sağlanamadı ({exc}). Yerel SQLite fallback etkinleştiriliyor..."
        )
        fallback_sqlite = f"sqlite:///{os.path.join(settings.RECORDINGS_DIR, 'gokboru.db')}"
        connect_args["check_same_thread"] = False
        engine = create_engine(fallback_sqlite, connect_args=connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """FastAPI rota bağımlılığı (Dependency Injection) için DB oturumu."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Tüm tabloları oluşturur ve varsayılan başlangıç verilerini ekler."""
    from backend.app.models import Camera, Violation, NotificationLog, User
    Base.metadata.create_all(bind=engine)
    logger.info("SQLAlchemy tabloları doğrulandı/oluşturuldu.")

    # Başlangıç seed verisi (Admin kullanıcı & Varsayılan Kamera)
    with SessionLocal() as db:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin_user = User(
                username="admin",
                full_name="GÖKBÖRÜ Sistem Yöneticisi",
                email="admin@gokboru.local",
                hashed_password="pbkdf2_sha256$29000$gokboru_hash$saltedadmin2026",
                role="ADMIN",
                is_active=True
            )
            db.add(admin_user)
            db.commit()
            logger.info("Varsayılan yönetici kullanıcısı (admin) oluşturuldu.")

        default_cam = db.query(Camera).filter(Camera.stream_key == "cam1").first()
        if not default_cam:
            cam1 = Camera(
                name="Ana Giriş / Turnike Kamerası",
                location="A Blok Zemin Kat",
                rtsp_url="rtsp://localhost:8554/cam1",
                stream_key="cam1",
                is_active=True,
                description="Dahili 1080p güvenlik kamerası RTSP akışı"
            )
            cam2 = Camera(
                name="Yangın Merdiveni ve Koridor",
                location="B Blok 2. Kat Koridor",
                rtsp_url="rtsp://localhost:8554/cam2",
                stream_key="cam2",
                is_active=True,
                description="Yüksek riskli kapalı alan denetim kamerası"
            )
            db.add_all([cam1, cam2])
            db.commit()
            logger.info("Varsayılan kamera kayıtları eklendi.")

        # Bilgisayarın dahili web kamerasını (0) her zaman kamera listesinde bulundur
        if db.query(Camera).filter(Camera.stream_key == "webcam").first() is None:
            webcam = Camera(
                name="Bilgisayar Web Kamerası (Dahili)",
                location="Yerel Cihaz (Webcam 0)",
                rtsp_url="0",
                stream_key="webcam",
                is_active=True,
                description="Bilgisayarın dahili veya USB web kamerası (OpenCV / Tarayıcı)"
            )
            db.add(webcam)
            db.commit()
            logger.info("Bilgisayar web kamerası (webcam) kamera listesine eklendi.")

        # Eski events_log.json dosyasından veritabanına otomatik geçiş (Migration)
        migrate_json_to_db(db)


def migrate_json_to_db(db: Session):
    """
    gokboru_panel.py tarafından üretilen recordings/events_log.json verilerini
    PostgreSQL / SQLAlchemy `ihlaller` tablosuna aktarır.
    """
    from backend.app.models import Violation, Camera
    if not os.path.exists(settings.EVENTS_JSON):
        return

    try:
        with open(settings.EVENTS_JSON, "r", encoding="utf-8") as f:
            legacy_events = json.load(f)
    except Exception as e:
        logger.warning(f"events_log.json okunamadı: {e}")
        return

    if not isinstance(legacy_events, list) or not legacy_events:
        return

    default_cam = db.query(Camera).first()
    default_cam_id = default_cam.id if default_cam else 1

    imported_count = 0
    for ev in legacy_events:
        ev_id = ev.get("id")
        if not ev_id:
            continue
        exists = db.query(Violation).filter(Violation.id == ev_id).first()
        if exists:
            continue

        # Tarih parse
        ts_str = ev.get("timestamp")
        try:
            ts_dt = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S") if ts_str else datetime.utcnow()
        except Exception:
            ts_dt = datetime.utcnow()

        v = Violation(
            id=ev_id,
            camera_id=default_cam_id,
            track_id=int(ev.get("track_id", 0)),
            timestamp=ts_dt,
            conf=float(ev.get("conf", 0.0)),
            y_rel=float(ev.get("y_rel", 0.0)),
            crowd_person_count=int(ev.get("crowd_person_count", 1)),
            source=str(ev.get("source", "Kamera")),
            snapshot_url=ev.get("snapshot_url"),
            person_crop_url=ev.get("person_crop_url"),
            clip_url=ev.get("clip_url"),
            status=ev.get("status", "CONFIRMED"),
            telegram_caption=ev.get("telegram_caption", ""),
            telegram_json_url=ev.get("telegram_json_url"),
            created_at=ts_dt
        )
        db.add(v)
        imported_count += 1

    if imported_count > 0:
        db.commit()
        logger.info(f"Eski JSON kayıtlarından {imported_count} ihlal veritabanına aktarıldı.")
