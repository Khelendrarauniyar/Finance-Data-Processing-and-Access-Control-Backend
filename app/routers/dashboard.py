from __future__ import annotations

from datetime import date, timedelta

from flask import Blueprint, jsonify, request
from sqlalchemy import func
from sqlalchemy.orm import Session
from werkzeug.exceptions import UnprocessableEntity

from app.core.security import require_roles
from app.database import get_db
from app.db_models import FinancialRecordTable
from app.models import RecordType, Role
from app.schemas import DashboardSummary, RecordRead

bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


def _actor_headers() -> tuple[str | None, str]:
    user_id = request.headers.get("X-User-Id")
    if not user_id:
        raise UnprocessableEntity("Missing X-User-Id header")
    return user_id, request.headers.get("X-User-Role", Role.viewer.value)


@bp.get("/summary")
def get_summary():
    with get_db() as db:
        actor_headers = _actor_headers()
        require_roles(Role.viewer, Role.analyst, Role.admin)(db, *actor_headers)

        active_records = db.query(FinancialRecordTable).filter(FinancialRecordTable.deleted_at.is_(None))

        total_income = db.query(func.coalesce(func.sum(FinancialRecordTable.amount), 0.0)).filter(
            FinancialRecordTable.deleted_at.is_(None),
            FinancialRecordTable.record_type == RecordType.income,
        ).scalar()
        total_expenses = db.query(func.coalesce(func.sum(FinancialRecordTable.amount), 0.0)).filter(
            FinancialRecordTable.deleted_at.is_(None),
            FinancialRecordTable.record_type == RecordType.expense,
        ).scalar()

        category_rows = (
            db.query(FinancialRecordTable.category, func.coalesce(func.sum(FinancialRecordTable.amount), 0.0))
            .filter(FinancialRecordTable.deleted_at.is_(None))
            .group_by(FinancialRecordTable.category)
            .all()
        )

        recent_records = active_records.order_by(FinancialRecordTable.created_at.desc()).limit(5).all()

        today = date.today()
        start_of_week = today - timedelta(days=today.weekday())
        start_of_month = today.replace(day=1)
        weekly_rows = (
            db.query(FinancialRecordTable.record_date, func.coalesce(func.sum(FinancialRecordTable.amount), 0.0))
            .filter(FinancialRecordTable.deleted_at.is_(None), FinancialRecordTable.record_date >= start_of_week)
            .group_by(FinancialRecordTable.record_date)
            .all()
        )
        monthly_rows = (
            db.query(FinancialRecordTable.record_date, func.coalesce(func.sum(FinancialRecordTable.amount), 0.0))
            .filter(FinancialRecordTable.deleted_at.is_(None), FinancialRecordTable.record_date >= start_of_month)
            .group_by(FinancialRecordTable.record_date)
            .all()
        )

        payload = DashboardSummary(
            total_income=float(total_income or 0.0),
            total_expenses=float(total_expenses or 0.0),
            net_balance=float((total_income or 0.0) - (total_expenses or 0.0)),
            category_totals={category: float(amount or 0.0) for category, amount in category_rows},
            recent_activity=[RecordRead.model_validate(record) for record in recent_records],
            weekly_trends={str(record_date): float(amount or 0.0) for record_date, amount in weekly_rows},
            monthly_trends={str(record_date): float(amount or 0.0) for record_date, amount in monthly_rows},
        )
        return jsonify(payload.model_dump(mode="json"))
