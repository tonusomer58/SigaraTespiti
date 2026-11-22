from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class NotificationLogResponse(BaseModel):
    id: int
    violation_id: str
    channel: str = Field(..., example="TELEGRAM", description="TELEGRAM | FCM | WEBSOCKET")
    status: str = Field(..., example="SENT", description="PENDING | SENT | FAILED | RETRYING")
    recipient: Optional[str] = None
    message_payload: Optional[str] = None
    error_message: Optional[str] = None
    retry_count: int = 0
    sent_at: Optional[datetime] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ManualDispatchReq(BaseModel):
    violation_id: str = Field(..., example="alert_20261122_123456_id4")
    channels: List[str] = Field(default=["telegram", "fcm", "websocket"], example=["telegram", "fcm"])
    custom_note: Optional[str] = Field(None, example="Acil güvenlik müdahalesi gerekiyor!")


class NotificationDispatchResult(BaseModel):
    ok: bool
    violation_id: str
    dispatched_channels: List[str]
    results: dict
