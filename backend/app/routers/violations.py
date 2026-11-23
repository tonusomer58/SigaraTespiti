from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from backend.app.database import get_db
from backend.app.models.violation import Violation
from backend.app.models.camera import Camera
from backend.app.schemas.violation import (
    ViolationCreate, ViolationStatusUpdate, ViolationResponse, ViolationListResponse
)
from backend.queue.memory_queue import memory_queue

router = APIRouter(prefix="/violations", tags=["İhlaller (Sigara & Tütün Tespiti)"])


def _to_response(v: Violation) -> ViolationResponse:
    res = ViolationResponse.model_validate(v)
    if v.camera:
        res.camera_name = v.camera.name
        res.camera_location = v.camera.location
    return res


@router.get("", response_model=ViolationListResponse, summary="İhlalleri Filtrele ve Sayfala")
def list_violations(
    camera_id: Optional[int] = Query(None, description="Kameraya göre filtrele"),
    status: Optional[str] = Query(None, description="CONFIRMED | DISPATCHED | FALSE_POSITIVE"),
    min_conf: Optional[float] = Query(None, ge=0.0, le=1.0, description="Minimum güven skoru"),
    page: int = Query(1, ge=1, description="Sayfa numarası"),
    page_size: int = Query(50, ge=1, le=200, description="Sayfa başı kayıt"),
    db: Session = Depends(get_db)
):
    """Veritabanında kayıtlı tüm sigara/tütün ihlallerini gelişmiş kriterlerle filtreler."""
    query = db.query(Violation).options(joinedload(Violation.camera))

    if camera_id is not None:
        query = query.filter(Violation.camera_id == camera_id)
    if status is not None:
        query = query.filter(Violation.status == status.upper())
    if min_conf is not None:
        query = query.filter(Violation.conf >= min_conf)

    total = query.count()
    items = query.order_by(Violation.timestamp.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return ViolationListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[_to_response(i) for i in items]
    )


@router.get("/{alert_id}", response_model=ViolationResponse, summary="İhlal Detayı")
def get_violation(alert_id: str, db: Session = Depends(get_db)):
    """Belirtilen alarm kimliğine ait kanıt fotoğrafları, kamera ve durum bilgilerini döner."""
    v = db.query(Violation).options(joinedload(Violation.camera)).filter(Violation.id == alert_id).first()
    if not v:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="İhlal kaydı bulunamadı.")
    return _to_response(v)


@router.post("", response_model=ViolationResponse, status_code=status.HTTP_201_CREATED, summary="Yeni İhlal Kaydet")
async def create_violation(payload: ViolationCreate, db: Session = Depends(get_db)):
    """
    Yapay zekâ motoru (GokboruEngine) tarafından tespit edilen yeni ihlali PostgreSQL'e kaydeder
    ve arka plan görev kuyruğuna (Celery / Redis) bildirim görevini iletir.
    """
    ts_now = datetime.utcnow()
    alert_id = payload.id or f"alert_{ts_now.strftime('%Y%m%d_%H%M%S')}_{payload.track_id}"

    # Kamera kontrolü
    cam = db.query(Camera).filter(Camera.id == payload.camera_id).first()
    if not cam:
        # Varsayılan ilk kamerayı seç veya oluştur
        cam = db.query(Camera).first()
        if not cam:
            cam = Camera(name="Varsayılan Kamera", location="Ana Alan", rtsp_url="0", stream_key="cam1")
            db.add(cam)
            db.commit()
            db.refresh(cam)
        cam_id = cam.id
    else:
        cam_id = cam.id

    data = payload.model_dump()
    data["id"] = alert_id
    data["camera_id"] = cam_id
    data["timestamp"] = ts_now

    violation = Violation(**data)
    db.add(violation)
    db.commit()
    db.refresh(violation)

    # Arka plan kuyruğuna bildirim gönderimini tetikle
    v_dict = {
        "id": alert_id,
        "track_id": violation.track_id,
        "conf": violation.conf,
        "y_rel": violation.y_rel,
        "crowd_person_count": violation.crowd_person_count,
        "timestamp": violation.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "snapshot_url": violation.snapshot_url,
        "clip_url": violation.clip_url
    }

    try:
        # Celery varsa Celery kuyruğuna gönder, yoksa bellek içi kuyruğa aktar
        from backend.queue.tasks import send_violation_notification
        send_violation_notification.delay(
            violation_dict=v_dict,
            channels=["telegram", "fcm"],
            camera_name=cam.name,
            location=cam.location
        )
    except Exception:
        # Celery/Redis aktif değilse bellek içi kuyruk devrede
        await memory_queue.enqueue(
            violation_dict=v_dict,
            channels=["telegram", "fcm"],
            camera_name=cam.name,
            location=cam.location
        )

    return _to_response(violation)


@router.post("/{alert_id}/flag", response_model=ViolationResponse, summary="Operatör Doğrulama / Yanlış Alarm İşaretleme")
def flag_violation(alert_id: str, payload: ViolationStatusUpdate, db: Session = Depends(get_db)):
    """Operatörün ihlali inceleyip onaylaması veya 'Yanlış Alarm' olarak işaretlemesi."""
    v = db.query(Violation).filter(Violation.id == alert_id).first()
    if not v:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="İhlal kaydı bulunamadı.")

    valid_statuses = {"CONFIRMED", "DISPATCHED", "FALSE_POSITIVE"}
    target_status = payload.status.upper()
    if target_status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Geçersiz durum. Geçerli değerler: {valid_statuses}"
        )

    v.status = target_status
    if payload.operator_notes:
        v.operator_notes = payload.operator_notes

    db.commit()
    db.refresh(v)

    try:
        from backend.app.routers import legacy
        from backend.app.config import settings
        if legacy.active_system is not None:
            for ev in legacy.active_system.events:
                if ev.get("id") == alert_id:
                    ev["status"] = target_status
                    if payload.operator_notes:
                        ev["operator_notes"] = payload.operator_notes
                    break
            legacy.active_system._save_json(settings.EVENTS_JSON, legacy.active_system.events[:200])
            legacy.active_system.broadcast_ws({
                "type": "violation_updated",
                "event": legacy._violation_to_legacy_dict(v),
            })
    except Exception:
        pass

    return _to_response(v)


@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT, summary="İhlal Kaydını Sil")
def delete_violation(alert_id: str, db: Session = Depends(get_db)):
    """Belirtilen ihlal kaydını veritabanından siler."""
    v = db.query(Violation).filter(Violation.id == alert_id).first()
    if not v:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="İhlal kaydı bulunamadı.")
    db.delete(v)
    db.commit()
    return None
