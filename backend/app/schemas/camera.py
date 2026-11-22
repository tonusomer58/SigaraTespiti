from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class CameraBase(BaseModel):
    name: str = Field(..., example="Turnike Kamerası 1", description="Kamera adı")
    location: str = Field(..., example="A Blok Zemin Kat", description="Fiziksel konum")
    rtsp_url: str = Field(..., example="rtsp://192.168.1.100:554/ch0", description="RTSP akış bağlantısı")
    stream_key: str = Field(..., example="cam1", description="MediaMTX yayın anahtarı")
    is_active: bool = Field(True, description="Kamera aktiflik durumu")
    description: Optional[str] = Field(None, example="Turnike bölgesini denetleyen 1080p kamera")


class CameraCreate(CameraBase):
    pass


class CameraUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    rtsp_url: Optional[str] = None
    stream_key: Optional[str] = None
    is_active: Optional[bool] = None
    description: Optional[str] = None


class CameraResponse(CameraBase):
    id: int
    created_at: datetime
    updated_at: datetime

    # MediaMTX tarafından türetilen canlı URL'ler
    webrtc_url: Optional[str] = None
    hls_url: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
