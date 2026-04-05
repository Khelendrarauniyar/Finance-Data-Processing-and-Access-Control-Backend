from __future__ import annotations

from datetime import date, datetime, timezone
from uuid import uuid4

from flask import Blueprint, jsonify, request
from sqlalchemy import and_
from sqlalchemy.orm import Session
from werkzeug.exceptions import BadRequest, NotFound, UnprocessableEntity

from app.core.security import require_roles
from app.database import get_db
from app.db_models import FinancialRecordTable
from app.models import RecordType, Role
from app.schemas import RecordCreate, RecordRead, RecordUpdate

bp = Blueprint("records", __name__, url_prefix="/records")


def _actor_headers() -> tuple[str | None, str]:
    user_id = request.headers.get("X-User-Id")
    if not user_id:
        raise UnprocessableEntity("Missing X-User-Id header")
    return user_id, request.headers.get("X-User-Role", Role.viewer.value)


def _serialize_record(record: FinancialRecordTable) -> dict:
    return RecordRead.model_validate(record).model_dump(mode="json")


def _parse_date_param(name: str) -> date | None:
    raw_value = request.args.get(name)
    if not raw_value:
        return None
    try:
        return date.fromisoformat(raw_value)
    except ValueError as exc:
        raise BadRequest(f"Invalid {name}") from exc


def _parse_record_type_param() -> RecordType | None:
    raw_value = request.args.get("record_type")
    if not raw_value:
        return None
    try:
        return RecordType(raw_value)
    except ValueError as exc:
        raise BadRequest("Invalid record_type") from exc


def _parse_int_param(name: str, default: int, minimum: int | None = None, maximum: int | None = None) -> int:
    raw_value = request.args.get(name)
    if raw_value is None or raw_value == "":
        value = default
    else:
        try:
            value = int(raw_value)
        except ValueError as exc:
            raise BadRequest(f"Invalid {name}") from exc
    if minimum is not None and value < minimum:
        raise BadRequest(f"Invalid {name}")
    if maximum is not None and value > maximum:
        raise BadRequest(f"Invalid {name}")
    return value


@bp.post("")
def create_record():
    payload = RecordCreate.model_validate(request.get_json(silent=True) or {})
    if payload.record_date > date.today():
        raise BadRequest("Record date cannot be in the future")
    with get_db() as db:
        actor_headers = _actor_headers()
        require_roles(Role.admin)(db, *actor_headers)
        record = FinancialRecordTable(
            id=str(uuid4()),
            user_id=payload.user_id,
            amount=payload.amount,
            record_type=payload.record_type,
            category=payload.category,
            record_date=payload.record_date,
            notes=payload.notes,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        response = jsonify(_serialize_record(record))
        response.status_code = 201
        return response


@bp.get("")
def list_records():
    start_date = _parse_date_param("start_date")
    end_date = _parse_date_param("end_date")
    category = request.args.get("category")
    record_type = _parse_record_type_param()
    limit = _parse_int_param("limit", 20, minimum=1, maximum=100)
    offset = _parse_int_param("offset", 0, minimum=0)

    if start_date and end_date and start_date > end_date:
        raise BadRequest("start_date cannot be after end_date")

    with get_db() as db:
        actor_headers = _actor_headers()
        require_roles(Role.analyst, Role.admin)(db, *actor_headers)
        query = db.query(FinancialRecordTable).filter(FinancialRecordTable.deleted_at.is_(None))
        conditions = []
        if start_date:
            conditions.append(FinancialRecordTable.record_date >= start_date)
        if end_date:
            conditions.append(FinancialRecordTable.record_date <= end_date)
        if category:
            conditions.append(FinancialRecordTable.category == category)
        if record_type:
            conditions.append(FinancialRecordTable.record_type == record_type)
        if conditions:
            query = query.filter(and_(*conditions))
        records = query.order_by(FinancialRecordTable.record_date.desc()).offset(offset).limit(limit).all()
        return jsonify([_serialize_record(record) for record in records])


@bp.get("/<record_id>")
def get_record(record_id: str):
    with get_db() as db:
        actor_headers = _actor_headers()
        require_roles(Role.analyst, Role.admin)(db, *actor_headers)
        record = db.get(FinancialRecordTable, record_id)
        if not record or record.deleted_at is not None:
            raise NotFound("Record not found")
        return jsonify(_serialize_record(record))


@bp.patch("/<record_id>")
def update_record(record_id: str):
    payload = RecordUpdate.model_validate(request.get_json(silent=True) or {})
    with get_db() as db:
        actor_headers = _actor_headers()
        require_roles(Role.admin)(db, *actor_headers)
        record = db.get(FinancialRecordTable, record_id)
        if not record or record.deleted_at is not None:
            raise NotFound("Record not found")
        if payload.amount is not None:
            record.amount = payload.amount
        if payload.record_type is not None:
            record.record_type = payload.record_type
        if payload.category is not None:
            record.category = payload.category
        if payload.record_date is not None:
            record.record_date = payload.record_date
        if payload.notes is not None:
            record.notes = payload.notes
        record.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(record)
        return jsonify(_serialize_record(record))


@bp.delete("/<record_id>")
def delete_record(record_id: str):
    with get_db() as db:
        actor_headers = _actor_headers()
        require_roles(Role.admin)(db, *actor_headers)
        record = db.get(FinancialRecordTable, record_id)
        if not record or record.deleted_at is not None:
            raise NotFound("Record not found")
        record.deleted_at = datetime.now(timezone.utc)
        record.updated_at = datetime.now(timezone.utc)
        db.commit()
        return ("", 204)
