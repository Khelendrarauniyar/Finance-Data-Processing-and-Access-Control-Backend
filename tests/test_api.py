from __future__ import annotations

from datetime import date
from uuid import uuid4

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, SessionLocal
from app.db_models import UserTable
from app.main import app
from app.models import Role


@pytest.fixture()
def client_and_db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    admin = UserTable(
        id=str(uuid4()),
        name="Admin",
        email="admin@example.com",
        role=Role.admin,
        is_active=True,
    )
    viewer = UserTable(
        id=str(uuid4()),
        name="Viewer",
        email="viewer@example.com",
        role=Role.viewer,
        is_active=True,
    )
    inactive_admin = UserTable(
        id=str(uuid4()),
        name="Inactive Admin",
        email="inactive@example.com",
        role=Role.admin,
        is_active=False,
    )
    db.add_all([admin, viewer, inactive_admin])
    db.commit()
    users = {
        "admin": {"id": admin.id, "role": admin.role},
        "viewer": {"id": viewer.id, "role": viewer.role},
        "inactive_admin": {"id": inactive_admin.id, "role": inactive_admin.role},
    }
    db.close()

    app.config["TESTING"] = True
    app.config["SESSION_FACTORY"] = TestingSessionLocal
    client = app.test_client()
    try:
        yield client, users
    finally:
        app.config["SESSION_FACTORY"] = SessionLocal
        app.config["TESTING"] = False


def auth_headers(user) -> dict[str, str]:
    return {"X-User-Id": user["id"], "X-User-Role": user["role"].value}


def test_health_check() -> None:
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_admin_can_create_user(client_and_db) -> None:
    client, users = client_and_db
    response = client.post(
        "/users",
        headers=auth_headers(users["admin"]),
        json={"name": "Analyst", "email": "analyst@example.com", "role": "analyst"},
    )
    assert response.status_code == 201
    assert response.get_json()["role"] == "analyst"


def test_viewer_cannot_create_user(client_and_db) -> None:
    client, users = client_and_db
    response = client.post(
        "/users",
        headers=auth_headers(users["viewer"]),
        json={"name": "Blocked", "email": "blocked@example.com", "role": "viewer"},
    )
    assert response.status_code == 403


def test_inactive_user_cannot_access_api(client_and_db) -> None:
    client, users = client_and_db
    response = client.get("/records", headers=auth_headers(users["inactive_admin"]))
    assert response.status_code == 403


def test_viewer_cannot_access_records(client_and_db) -> None:
    client, users = client_and_db
    response = client.get("/records", headers=auth_headers(users["viewer"]))
    assert response.status_code == 403


def test_record_filters_and_dashboard_summary(client_and_db) -> None:
    client, users = client_and_db
    create_one = client.post(
        "/records",
        headers=auth_headers(users["admin"]),
        json={
            "amount": 1250.0,
            "record_type": "income",
            "category": "sales",
            "record_date": str(date.today()),
            "notes": "monthly revenue",
            "user_id": users["admin"]["id"],
        },
    )
    assert create_one.status_code == 201

    filtered = client.get(
        "/records",
        headers=auth_headers(users["admin"]),
        query_string={"category": "sales", "limit": 10, "offset": 0},
    )
    assert filtered.status_code == 200
    assert len(filtered.get_json()) == 1

    summary = client.get("/dashboard/summary", headers=auth_headers(users["viewer"]))
    assert summary.status_code == 200
    payload = summary.get_json()
    assert payload["total_income"] == 1250.0
    assert payload["net_balance"] == 1250.0


def test_invalid_date_range_is_rejected(client_and_db) -> None:
    client, users = client_and_db
    response = client.get(
        "/records",
        headers=auth_headers(users["viewer"]),
        query_string={"start_date": "2026-04-03", "end_date": "2026-04-01"},
    )
    assert response.status_code == 400
