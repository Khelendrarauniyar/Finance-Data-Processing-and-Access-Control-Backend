from __future__ import annotations

from dataclasses import dataclass

from werkzeug.exceptions import BadRequest, Forbidden, NotFound
from sqlalchemy.orm import Session

from app.database import get_db
from app.db_models import UserTable
from app.models import Role


@dataclass(frozen=True)
class Actor:
    id: str
    role: Role


def get_current_user_role(x_user_role: str = Role.viewer.value) -> Role:
    try:
        return Role(x_user_role)
    except ValueError as exc:
        raise BadRequest("Invalid role header") from exc


def get_current_actor(db: Session, x_user_id: str, x_user_role: str = Role.viewer.value) -> Actor:
    try:
        role = Role(x_user_role)
    except ValueError as exc:
        raise BadRequest("Invalid role header") from exc

    user = db.get(UserTable, x_user_id)
    if not user:
        raise NotFound("User not found")
    if not user.is_active:
        raise Forbidden("User is inactive")
    if user.role != role:
        raise Forbidden("Role does not match active user")
    return Actor(id=user.id, role=user.role)


def require_roles(*allowed_roles: Role):
    def dependency(db: Session, x_user_id: str, x_user_role: str = Role.viewer.value) -> Actor:
        actor = get_current_actor(db, x_user_id, x_user_role)
        if actor.role not in allowed_roles:
            raise Forbidden("Insufficient permissions")
        return actor

    return dependency


def ensure_active_user(db: Session, user_id: str) -> UserTable:
    user = db.get(UserTable, user_id)
    if not user:
        raise NotFound("User not found")
    if not user.is_active:
        raise Forbidden("User is inactive")
    return user
