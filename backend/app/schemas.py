from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class InquiryCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    phone: str = Field(..., min_length=7, max_length=30)
    address: str | None = Field(default=None, max_length=300)
    message: str = Field(..., min_length=5, max_length=4000)
    source_page: str = Field(default="contact-us", max_length=60)

    @field_validator("name", "phone", "message", "source_page")
    @classmethod
    def strip_required(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty or whitespace")
        return cleaned

    @field_validator("address")
    @classmethod
    def strip_optional(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class InquiryStatusUpdate(BaseModel):
    status: Literal["new", "reviewed", "scheduled", "closed"]


class InquiryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    phone: str
    address: str | None
    message: str
    source_page: str
    status: str
    created_at: datetime


class NewsletterCreate(BaseModel):
    email: EmailStr


class NewsletterResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    is_active: bool
    subscribed_at: datetime
    message: str = "Subscribed successfully."


class HealthResponse(BaseModel):
    status: str
    app: str
    database_name: str
    database_connected: bool
    error: str | None = None
