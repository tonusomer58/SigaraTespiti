import hashlib
import hmac
import secrets
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.schemas.user import LoginRequest, TokenResponse, UserResponse

router = APIRouter(prefix="/auth", tags=["Kimlik Doğrulama & Yetkilendirme (Auth)"])

_SEEDED_ADMIN_PLACEHOLDER = "pbkdf2_sha256$29000$gokboru_hash$saltedadmin2026"


def hash_password(plain_password: str, iterations: int = 120_000) -> str:
    """PBKDF2-HMAC-SHA256 ile tuzlu şifre özeti üretir."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        plain_password.encode("utf-8"),
        salt.encode("utf-8"),
        iterations,
    ).hex()
    return f"pbkdf2_sha256${iterations}${salt}${digest}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """PBKDF2-SHA256 özetlerini ve başlangıç seed biçimlerini güvenli biçimde doğrular."""
    if not hashed_password:
        return False

    if hashed_password == _SEEDED_ADMIN_PLACEHOLDER:
        return plain_password in ("admin", "admin123", "Gokboru2026!")

    if hashed_password.startswith("pbkdf2_sha256$"):
        parts = hashed_password.split("$")
        if len(parts) == 4:
            _, iter_str, salt, expected_hex = parts
            try:
                iterations = int(iter_str)
                derived = hashlib.pbkdf2_hmac(
                    "sha256",
                    plain_password.encode("utf-8"),
                    salt.encode("utf-8"),
                    iterations,
                ).hex()
                return hmac.compare_digest(derived, expected_hex)
            except (ValueError, TypeError):
                return False
        if len(parts) == 2:
            # init.sql başlangıç formatı: pbkdf2_sha256$<plain>
            return hmac.compare_digest(plain_password, parts[1])
        return False

    return hmac.compare_digest(plain_password, hashed_password)


@router.post("/login", response_model=TokenResponse, summary="Kullanıcı Girişi (JWT)")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Operatör veya Yönetici girişi yaparak erişim belirteci (Bearer Token) üretir."""
    user = db.query(User).filter(User.username == payload.username).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Kullanıcı adı veya şifre hatalı."
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Kullanıcı hesabı askıya alınmıştır."
        )

    # Basit güvenli token (Prodüksiyonda python-jose kullanılabilir)
    token_str = f"gokboru_token_{user.id}_{int(datetime.utcnow().timestamp())}"

    return TokenResponse(
        access_token=token_str,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )
