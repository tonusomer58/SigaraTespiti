from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class ViolationBase(BaseModel):
    camera_id: int = Field(..., example=1, description="İhlalin gerçekleştiği kamera ID'si")
    track_id: int = Field(..., example=4, description="ByteTrack kişi takip kimliği")
    conf: float = Field(..., ge=0.0, le=1.0, example=0.875, description="Sigara tespit güven skoru")
    y_rel: float = Field(..., example=0.45, description="Göreceli-Y yüksekliği (-0.05..0.85 bandı)")
    crowd_person_count: int = Field(1, description="Karedeki toplam kişi sayısı")
    source: Optional[str] = Field(None, example="rtsp://192.168.1.100:554/ch0")
    snapshot_url: str = Field(..., example="/media/alerts/violation_20261122_123456_id4.jpg")
    person_crop_url: Optional[str] = None
    clip_url: Optional[str] = None
    status: str = Field("CONFIRMED", example="CONFIRMED", description="CONFIRMED | DISPATCHED | FALSE_POSITIVE")
    operator_notes: Optional[str] = None
    telegram_caption: Optional[str] = None
    telegram_json_url: Optional[str] = None


class ViolationCreate(ViolationBase):
    id: Optional[str] = Field(None, description="Opsiyonel benzersiz ID (verilmezse otomatik üretilir)")


class ViolationStatusUpdate(BaseModel):
    status: str = Field(..., example="DISPATCHED", description="Yeni durum: CONFIRMED | DISPATCHED | FALSE_POSITIVE")
    operator_notes: Optional[str] = Field(None, example="Güvenlik ekibi yönlendirildi.")


class ViolationResponse(ViolationBase):
    id: str
    timestamp: datetime
    created_at: datetime
    updated_at: datetime

    # Kamera bilgisi (opsiyonel ilişki)
    camera_name: Optional[str] = None
    camera_location: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ViolationListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[ViolationResponse]
