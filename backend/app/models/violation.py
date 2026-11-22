from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from backend.app.database import Base


class Violation(Base):
    """
    Sigara/Tütün İhlal Kayıtları Tablosu (`ihlaller`)
    Melih Başaran — İP 3.1 & 3.2
    """
    __tablename__ = "ihlaller"

    id = Column(String(80), primary_key=True, index=True, comment="Benzersiz Alarm Kimliği (Örn: alert_20261122_123456_id4)")
    camera_id = Column(Integer, ForeignKey("kameralar.id", ondelete="CASCADE"), nullable=False, index=True)
    track_id = Column(Integer, nullable=False, index=True, comment="ByteTrack Kişi Takip ID'si")
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True, comment="İhlal Anı Zaman Damgası")
    conf = Column(Float, nullable=False, comment="YOLO Sigara Tespit Güven Skoru (0.00 - 1.00)")
    y_rel = Column(Float, nullable=False, comment="Göreceli Y Yüksekliği (-0.05..0.85 bandı)")
    crowd_person_count = Column(Integer, default=1, nullable=False, comment="Karedeki Toplam Kişi Sayısı")
    source = Column(String(255), nullable=True, comment="Video Kaynağı veya Dosya Adı")

    # Medya ve Kanıt Yolları
    snapshot_url = Column(String(500), nullable=False, comment="HUD ve Bounding Box İşaretli Kanıt Fotoğrafı")
    person_crop_url = Column(String(500), nullable=True, comment="Yalnızca İhlalci Kişinin Kırpılmış Görseli")
    clip_url = Column(String(500), nullable=True, comment="İhlal Öncesi ve Sonrası H.264 MP4 Video Klibi")

    # Durum & Doğrulama
    # Değerler: CONFIRMED (Doğrulandı), DISPATCHED (Ekiplere Bildirildi), FALSE_POSITIVE (Yanlış Alarm)
    status = Column(String(30), default="CONFIRMED", nullable=False, index=True)
    operator_notes = Column(Text, nullable=True, comment="Operatörün İnceleme Notu")
    telegram_caption = Column(Text, nullable=True, comment="Telegram Bildirim Başlığı/Metni")
    telegram_json_url = Column(String(500), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # İlişkiler
    camera = relationship("Camera", back_populates="violations")
    notification_logs = relationship("NotificationLog", back_populates="violation", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Violation(id='{self.id}', camera_id={self.camera_id}, track_id={self.track_id}, status='{self.status}')>"
