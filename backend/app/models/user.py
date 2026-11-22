from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from backend.app.database import Base


class User(Base):
    """
    Sistem Kullanıcıları ve Yetkilendirme Tablosu (`kullanicilar`)
    Melih Başaran — İP 3.1 & 3.5
    """
    __tablename__ = "kullanicilar"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=True)
    full_name = Column(String(120), nullable=False)
    hashed_password = Column(String(255), nullable=False)

    # Rol: ADMIN | OPERATOR | VIEWER
    role = Column(String(20), default="OPERATOR", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    # Mobil FCM Bildirim Token'ı
    fcm_token = Column(String(500), nullable=True, comment="Mobil Cihaz FCM Bildirim Belirteci")

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"
