from __future__ import annotations

from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, Date, DateTime, Enum, Float, ForeignKey, String, Text
from sqlalchemy.orm import relationship

from app.database import Base
from app.models import RecordType, Role


class UserTable(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    role = Column(Enum(Role), nullable=False, default=Role.viewer)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    records = relationship("FinancialRecordTable", back_populates="user")


class FinancialRecordTable(Base):
    __tablename__ = "financial_records"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=True, index=True)
    amount = Column(Float, nullable=False)
    record_type = Column(Enum(RecordType), nullable=False, index=True)
    category = Column(String(120), nullable=False, index=True)
    record_date = Column(Date, nullable=False, index=True)
    notes = Column(Text, nullable=False, default="")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    deleted_at = Column(DateTime, nullable=True)

    user = relationship("UserTable", back_populates="records")
