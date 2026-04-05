from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import RecordType, Role


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    role: Role = Role.viewer


class UserUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    role: Optional[Role] = None
    is_active: Optional[bool] = None


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    email: EmailStr
    role: Role
    is_active: bool
    created_at: datetime
    updated_at: datetime


class RecordCreate(BaseModel):
    amount: float = Field(gt=0)
    record_type: RecordType
    category: str = Field(min_length=1, max_length=120)
    record_date: date
    notes: str = Field(default="", max_length=1000)
    user_id: Optional[str] = None


class RecordUpdate(BaseModel):
    amount: Optional[float] = Field(default=None, gt=0)
    record_type: Optional[RecordType] = None
    category: Optional[str] = Field(default=None, min_length=1, max_length=120)
    record_date: Optional[date] = None
    notes: Optional[str] = Field(default=None, max_length=1000)


class RecordRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    amount: float
    record_type: RecordType
    category: str
    record_date: date
    notes: str
    user_id: Optional[str]
    created_at: datetime
    updated_at: datetime


class DashboardSummary(BaseModel):
    total_income: float
    total_expenses: float
    net_balance: float
    category_totals: dict[str, float]
    recent_activity: list[RecordRead]
    weekly_trends: dict[str, float]
    monthly_trends: dict[str, float]
