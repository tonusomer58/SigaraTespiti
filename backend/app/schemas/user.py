import re
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, field_validator

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _validate_email_syntax(v: Optional[str]) -> Optional[str]:
    if v is None:
        return None
    cleaned = v.strip()
    if not _EMAIL_RE.match(cleaned):
        raise ValueError("Geçerli bir e-posta adresi giriniz (ör. admin@gokboru.local)")
    return cleaned


class UserBase(BaseModel):
    username: str = Field(..., example="operator1")
    full_name: str = Field(..., example="Ahmet Yılmaz")
    email: Optional[str] = Field(None, example="operator1@gokboru.local")
    role: str = Field("OPERATOR", example="OPERATOR", description="ADMIN | OPERATOR | VIEWER")
    is_active: bool = True

    @field_validator("email")
    @classmethod
    def check_email(cls, v: Optional[str]) -> Optional[str]:
        return _validate_email_syntax(v)


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, example="GuvenliSifre2026!")


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None

    @field_validator("email")
    @classmethod
    def check_email(cls, v: Optional[str]) -> Optional[str]:
        return _validate_email_syntax(v)


class UserFCMTokenUpdate(BaseModel):
    fcm_token: str = Field(..., example="dK8a3-example-fcm-token-xyz")


class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class LoginRequest(BaseModel):
    username: str = Field(..., example="admin")
    password: str = Field(..., example="admin123")
