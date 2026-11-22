from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, EmailStr, ConfigDict


class UserBase(BaseModel):
    username: str = Field(..., example="operator1")
    full_name: str = Field(..., example="Ahmet Yılmaz")
    email: Optional[EmailStr] = Field(None, example="operator1@gokboru.local")
    role: str = Field("OPERATOR", example="OPERATOR", description="ADMIN | OPERATOR | VIEWER")
    is_active: bool = True


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, example="GuvenliSifre2026!")


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None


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
