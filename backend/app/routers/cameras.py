from urllib.parse import urlparse
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.camera import Camera
from backend.app.schemas.camera import CameraCreate, CameraUpdate, CameraResponse
from backend.app.config import settings

router = APIRouter(prefix="/cameras", tags=["Kameralar (CCTV & RTSP Yönetimi)"])


def _populate_stream_urls(cam: Camera) -> CameraResponse:
    res = CameraResponse.model_validate(cam)
    parsed = urlparse(settings.MEDIAMTX_PUBLIC_URL or "")
    pub_host = parsed.hostname or ("localhost" if settings.MEDIAMTX_HOST == "mediamtx" else settings.MEDIAMTX_HOST)
    # MediaMTX WebRTC (WHEP) ve HLS bağlantı linkleri
    base_webrtc = f"http://{pub_host}:{settings.MEDIAMTX_WEBRTC_PORT}"
    base_hls = f"http://{pub_host}:{settings.MEDIAMTX_HLS_PORT}"
    res.webrtc_url = f"{base_webrtc}/{cam.stream_key}/whep"
    res.hls_url = f"{base_hls}/{cam.stream_key}/index.m3u8"
    return res


@router.get("", response_model=List[CameraResponse], summary="Tüm Kameraları Listele")
def list_cameras(db: Session = Depends(get_db)):
    """Sistemde kayıtlı tüm güvenlik kameralarını ve canlı akış URL'lerini listeler."""
    cameras = db.query(Camera).order_by(Camera.id.asc()).all()
    return [_populate_stream_urls(c) for c in cameras]


@router.post("", response_model=CameraResponse, status_code=status.HTTP_201_CREATED, summary="Yeni Kamera Ekle")
def create_camera(payload: CameraCreate, db: Session = Depends(get_db)):
    """Sisteme yeni bir IP kamera veya RTSP akışı kaydeder."""
    existing = db.query(Camera).filter(Camera.stream_key == payload.stream_key).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"'{payload.stream_key}' yayın anahtarı (stream_key) zaten kullanımda."
        )

    cam = Camera(**payload.model_dump())
    db.add(cam)
    db.commit()
    db.refresh(cam)
    return _populate_stream_urls(cam)


@router.get("/{camera_id}", response_model=CameraResponse, summary="Kamera Detayı Getir")
def get_camera(camera_id: int, db: Session = Depends(get_db)):
    """Belirtilen kamera kimliğine sahip kameranın ayrıntılarını döndürür."""
    cam = db.query(Camera).filter(Camera.id == camera_id).first()
    if not cam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kamera bulunamadı.")
    return _populate_stream_urls(cam)


@router.put("/{camera_id}", response_model=CameraResponse, summary="Kamera Güncelle")
def update_camera(camera_id: int, payload: CameraUpdate, db: Session = Depends(get_db)):
    """Kamera bilgilerini (RTSP linki, isim, konum) günceller."""
    cam = db.query(Camera).filter(Camera.id == camera_id).first()
    if not cam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kamera bulunamadı.")

    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(cam, k, v)

    db.commit()
    db.refresh(cam)
    return _populate_stream_urls(cam)


@router.delete("/{camera_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Kamera Sil")
def delete_camera(camera_id: int, db: Session = Depends(get_db)):
    """Kamerayı sistemden kaldırır."""
    cam = db.query(Camera).filter(Camera.id == camera_id).first()
    if not cam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kamera bulunamadı.")
    db.delete(cam)
    db.commit()
    return None


@router.post("/{camera_id}/toggle", response_model=CameraResponse, summary="Kamera Aktif/Pasif Durumunu Değiştir")
def toggle_camera(camera_id: int, db: Session = Depends(get_db)):
    """Kameranın aktiflik durumunu tersine çevirir."""
    cam = db.query(Camera).filter(Camera.id == camera_id).first()
    if not cam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kamera bulunamadı.")
    cam.is_active = not cam.is_active
    db.commit()
    db.refresh(cam)
    return _populate_stream_urls(cam)
