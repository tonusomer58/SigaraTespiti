from urllib.parse import urlparse
from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import httpx

from backend.app.database import get_db
from backend.app.models.camera import Camera
from backend.app.config import settings

router = APIRouter(prefix="/stream", tags=["Canlı Akış & MediaMTX (WebRTC / HLS / RTSP)"])


def _get_mediamtx_browser_host() -> str:
    parsed = urlparse(settings.MEDIAMTX_PUBLIC_URL or "")
    if parsed.hostname:
        return parsed.hostname
    return "localhost" if settings.MEDIAMTX_HOST == "mediamtx" else settings.MEDIAMTX_HOST


@router.get("/info", summary="Canlı Akış Sunucusu Bilgileri")
def get_stream_server_info():
    """MediaMTX canlı akış sunucusunun RTSP, WebRTC ve HLS port/erişim detaylarını döndürür."""
    pub_host = _get_mediamtx_browser_host()
    return {
        "server": "MediaMTX / go2rtc High-Concurrency Live Media Server",
        "latency_target": "<500 ms (WebRTC WHEP)",
        "ports": {
            "rtsp": settings.MEDIAMTX_RTSP_PORT,
            "webrtc": settings.MEDIAMTX_WEBRTC_PORT,
            "hls": settings.MEDIAMTX_HLS_PORT,
            "api": settings.MEDIAMTX_API_PORT
        },
        "protocols": {
            "webrtc_whep": f"http://{pub_host}:{settings.MEDIAMTX_WEBRTC_PORT}/{{stream_key}}/whep",
            "hls": f"http://{pub_host}:{settings.MEDIAMTX_HLS_PORT}/{{stream_key}}/index.m3u8",
            "rtsp": f"rtsp://{settings.MEDIAMTX_HOST}:{settings.MEDIAMTX_RTSP_PORT}/{{stream_key}}"
        }
    }


@router.get("/cameras", summary="Aktif Kameraların WebRTC & HLS Bağlantıları")
def get_camera_streams(db: Session = Depends(get_db)):
    """Tüm aktif kameraların WebRTC (<500ms) ve HLS canlı yayın linklerini listeler."""
    pub_host = _get_mediamtx_browser_host()
    cameras = db.query(Camera).filter(Camera.is_active == True).all()
    results = []
    for c in cameras:
        results.append({
            "camera_id": c.id,
            "name": c.name,
            "location": c.location,
            "stream_key": c.stream_key,
            "webrtc_url": f"http://{pub_host}:{settings.MEDIAMTX_WEBRTC_PORT}/{c.stream_key}/whep",
            "hls_url": f"http://{pub_host}:{settings.MEDIAMTX_HLS_PORT}/{c.stream_key}/index.m3u8",
            "rtsp_url": c.rtsp_url,
            "latency": "<500ms"
        })
    return {"cameras": results}


@router.get("/mediamtx/status", summary="MediaMTX API Durumu")
async def get_mediamtx_status():
    """MediaMTX v3 yönetim API'sinden (/v3/paths/list) aktif yayın ve istemci durumunu çeker."""
    api_url = f"http://{settings.MEDIAMTX_HOST}:{settings.MEDIAMTX_API_PORT}/v3/paths/list"
    try:
        async with httpx.AsyncClient(timeout=3.0, trust_env=False) as client:
            resp = await client.get(api_url)
            if resp.status_code == 200:
                return {"online": True, "data": resp.json()}
    except Exception as e:
        pass
    return {
        "online": False,
        "message": f"MediaMTX API ({api_url}) şu an erişilemiyor. (Docker veya yerel servis başlatılmalı)"
    }
