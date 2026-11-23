from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.routers.auth import hash_password
from backend.app.schemas.user import UserCreate, UserUpdate, UserFCMTokenUpdate, UserResponse

router = APIRouter(prefix="/users", tags=["Kullanıcılar & Mobil Cihazlar"])


@router.get("", response_model=List[UserResponse], summary="Kullanıcıları Listele")
def list_users(db: Session = Depends(get_db)):
    """Sistemdeki tüm operatör ve yöneticileri listeler."""
    return db.query(User).all()


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED, summary="Yeni Kullanıcı Oluştur")
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    """Yeni bir operatör hesabı açar."""
    existing = db.query(User).filter(User.username == payload.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Bu kullanıcı adı zaten mevcut.")

    user = User(
        username=payload.username,
        full_name=payload.full_name,
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role=payload.role,
        is_active=payload.is_active
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.put("/{user_id}/fcm-token", response_model=UserResponse, summary="Mobil FCM Token Güncelle")
def update_fcm_token(user_id: int, payload: UserFCMTokenUpdate, db: Session = Depends(get_db)):
    """Saha personelinin mobil cihazından gelen Firebase Cloud Messaging bildirim belirtecini kaydeder."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı.")

    user.fcm_token = payload.fcm_token
    db.commit()
    db.refresh(user)
    return user
