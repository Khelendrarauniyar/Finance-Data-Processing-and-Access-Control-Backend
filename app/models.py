from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Optional
from uuid import uuid4


class Role(str, Enum):
    viewer = "viewer"
    analyst = "analyst"
    admin = "admin"


class RecordType(str, Enum):
    income = "income"
    expense = "expense"


@dataclass
class User:
    name: str
    email: str
    role: Role = Role.viewer
    is_active: bool = True
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class FinancialRecord:
    amount: float
    record_type: RecordType
    category: str
    record_date: date
    notes: str = ""
    user_id: Optional[str] = None
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    deleted_at: Optional[datetime] = None
