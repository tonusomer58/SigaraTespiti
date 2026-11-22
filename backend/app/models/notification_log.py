from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from backend.app.database import Base


class NotificationLog(Base):
    """
    Çok Kanallı Bildirim Günlükleri Tablosu (`bildirim_loglari`)
    Melih Başaran — İP 4.1 - 4.5
    """
    __tablename__ = "bildirim_loglari"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    violation_id = Column(String(80), ForeignKey("ihlaller.id", ondelete="CASCADE"), nullable=False, index=True)

    # Bildirim Kanalı: TELEGRAM | FCM | WEBSOCKET | SMS
    channel = Column(String(30), nullable=False, index=True, comment="Bildirim Kanalı")

    # Durum: PENDING (Kuyrukta), SENT (Başarıyla Gönderildi), FAILED (Hata), RETRYING (Tekrar Deneniyor)
    status = Column(String(30), default="PENDING", nullable=False, index=True)

    recipient = Column(String(200), nullable=True, comment="Alıcı (Chat ID, FCM Topic/Token, vb.)")
    message_payload = Column(Text, nullable=True, comment="Gönderilen JSON Yükü / Metin")
    error_message = Column(Text, nullable=True, comment="Hata Oluştuysa Detayı")
    retry_count = Column(Integer, default=0, nullable=False, comment="Yeniden Deneme Sayısı")

    sent_at = Column(DateTime, nullable=True, comment="Başarılı İletim Zamanı")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # İlişkiler
    violation = relationship("Violation", back_populates="notification_logs")

    def __repr__(self):
        return f"<NotificationLog(id={self.id}, violation='{self.violation_id}', channel='{self.channel}', status='{self.status}')>"
