from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from flask import Blueprint, jsonify, request
from sqlalchemy.orm import Session
from werkzeug.exceptions import Conflict, NotFound, UnprocessableEntity

from app.core.security import require_roles
from app.database import get_db
from app.db_models import UserTable
from app.models import Role
from app.schemas import UserCreate, UserRead, UserUpdate

bp = Blueprint("users", __name__, url_prefix="/users")


def _actor_headers() -> tuple[str | None, str]:
    user_id = request.headers.get("X-User-Id")
    if not user_id:
        raise UnprocessableEntity("Missing X-User-Id header")
    return user_id, request.headers.get("X-User-Role", Role.viewer.value)


def _serialize_user(user: UserTable) -> dict:
    return UserRead.model_validate(user).model_dump(mode="json")


@bp.post("")
def create_user():
    payload = UserCreate.model_validate(request.get_json(silent=True) or {})
    with get_db() as db:
        actor_headers = _actor_headers()
        require_roles(Role.admin)(db, *actor_headers)
        existing = db.query(UserTable).filter(UserTable.email == payload.email).first()
        if existing:
            raise Conflict("Email already exists")
        user = UserTable(
            id=str(uuid4()),
            name=payload.name,
            email=payload.email,
            role=payload.role,
            is_active=True,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        response = jsonify(_serialize_user(user))
        response.status_code = 201
        return response


@bp.get("")
def list_users():
    with get_db() as db:
        actor_headers = _actor_headers()
        require_roles(Role.admin)(db, *actor_headers)
        users = db.query(UserTable).order_by(UserTable.created_at.desc()).all()
        return jsonify([_serialize_user(user) for user in users])


@bp.patch("/<user_id>")
def update_user(user_id: str):
    payload = UserUpdate.model_validate(request.get_json(silent=True) or {})
    with get_db() as db:
        actor_headers = _actor_headers()
        require_roles(Role.admin)(db, *actor_headers)
        user = db.get(UserTable, user_id)
        if not user:
            raise NotFound("User not found")
        if payload.name is not None:
            user.name = payload.name
        if payload.role is not None:
            user.role = payload.role
        if payload.is_active is not None:
            user.is_active = payload.is_active
        user.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)
        return jsonify(_serialize_user(user))


@bp.post("/<user_id>/activate")
def activate_user(user_id: str):
    with get_db() as db:
        actor_headers = _actor_headers()
        require_roles(Role.admin)(db, *actor_headers)
        user = db.get(UserTable, user_id)
        if not user:
            raise NotFound("User not found")
        user.is_active = True
        user.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)
        return jsonify(_serialize_user(user))


@bp.post("/<user_id>/deactivate")
def deactivate_user(user_id: str):
    with get_db() as db:
        actor_headers = _actor_headers()
        require_roles(Role.admin)(db, *actor_headers)
        user = db.get(UserTable, user_id)
        if not user:
            raise NotFound("User not found")
        user.is_active = False
        user.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)
        return jsonify(_serialize_user(user))
