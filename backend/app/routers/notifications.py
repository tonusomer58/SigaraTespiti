from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.notification_log import NotificationLog
from backend.app.models.violation import Violation
from backend.app.schemas.notification import (
    NotificationLogResponse, ManualDispatchReq, NotificationDispatchResult
)
from backend.notifications.dispatcher import dispatcher

router = APIRouter(prefix="/notifications", tags=["Bildirimler (Telegram & FCM & WebSocket)"])


@router.get("/logs", response_model=List[NotificationLogResponse], summary="Bildirim Günlüklerini Listele")
def list_notification_logs(
    channel: Optional[str] = Query(None, description="TELEGRAM | FCM | WEBSOCKET"),
    status: Optional[str] = Query(None, description="SENT | FAILED | RETRYING"),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """PostgreSQL `bildirim_loglari` tablosundan bildirim iletim geçmişini çeker."""
    q = db.query(NotificationLog)
    if channel:
        q = q.filter(NotificationLog.channel == channel.upper())
    if status:
        q = q.filter(NotificationLog.status == status.upper())

    logs = q.order_by(NotificationLog.created_at.desc()).limit(limit).all()
    return logs


@router.post("/dispatch", response_model=NotificationDispatchResult, summary="Manuel Bildirim Gönder")
async def manual_dispatch(payload: ManualDispatchReq, db: Session = Depends(get_db)):
    """Operatörün belirli bir ihlal kaydını Telegram veya Mobil FCM'e manuel olarak yeniden iletmesi."""
    v = db.query(Violation).filter(Violation.id == payload.violation_id).first()
    if not v:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="İhlal kaydı bulunamadı.")

    cam_name = v.camera.name if v.camera else "Güvenlik Kamerası"
    location = v.camera.location if v.camera else "Belirtilmemiş"

    v_dict = {
        "id": v.id,
        "track_id": v.track_id,
        "conf": v.conf,
        "y_rel": v.y_rel,
        "crowd_person_count": v.crowd_person_count,
        "timestamp": v.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "snapshot_url": v.snapshot_url,
        "clip_url": v.clip_url
    }

    res = await dispatcher.dispatch_violation(
        violation=v_dict,
        channels=payload.channels,
        camera_name=cam_name,
        location=location,
        db=db
    )

    return NotificationDispatchResult(
        ok=res.get("ok", False),
        violation_id=v.id,
        dispatched_channels=payload.channels,
        results=res.get("results", {})
    )
