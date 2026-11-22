from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from backend.app.database import Base


class Camera(Base):
    """
    Güvenlik Kameraları Tablosu (`kameralar`)
    Melih Başaran — İP 3.1 & 3.2
    """
    __tablename__ = "kameralar"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(120), nullable=False, index=True, comment="Kamera Tanımlayıcı Adı (Örn: Koridor-1)")
    location = Column(String(200), nullable=False, comment="Fiziksel Konum / Bölge (Örn: A Blok Zemin Kat)")
    rtsp_url = Column(String(500), nullable=False, comment="Kamera Ham RTSP Akış Adresi")
    stream_key = Column(String(80), unique=True, index=True, nullable=False, comment="MediaMTX Yayın Anahtarı (Örn: cam1)")
    is_active = Column(Boolean, default=True, nullable=False, comment="Kamera Aktif / Pasif Durumu")
    description = Column(Text, nullable=True, comment="Ek Açıklama ve Operasyonel Notlar")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # İlişkiler
    violations = relationship("Violation", back_populates="camera", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Camera(id={self.id}, name='{self.name}', key='{self.stream_key}', active={self.is_active})>"
