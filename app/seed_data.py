from __future__ import annotations

import sys
from pathlib import Path
from datetime import date, datetime, timedelta, timezone

from sqlalchemy.orm import Session

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.db_models import FinancialRecordTable, UserTable
from app.models import RecordType, Role


def seed_sample_data(db: Session) -> None:
    now = datetime.now(timezone.utc)
    legacy_seed_email_map = {
        "00000000-0000-0000-0000-000000000001": "admin@example.com",
        "00000000-0000-0000-0000-000000000002": "analyst@example.com",
        "00000000-0000-0000-0000-000000000003": "viewer@example.com",
    }

    repaired = False
    for user_id, repaired_email in legacy_seed_email_map.items():
        user = db.get(UserTable, user_id)
        if user and isinstance(user.email, str) and user.email.endswith(".local"):
            user.email = repaired_email
            user.updated_at = now
            repaired = True

    if repaired:
        db.commit()

    if db.query(UserTable).first() or db.query(FinancialRecordTable).first():
        return

    admin = UserTable(
        id="00000000-0000-0000-0000-000000000001",
        name="Seed Admin",
        email="admin@example.com",
        role=Role.admin,
        is_active=True,
        created_at=now,
        updated_at=now,
    )
    analyst = UserTable(
        id="00000000-0000-0000-0000-000000000002",
        name="Seed Analyst",
        email="analyst@example.com",
        role=Role.analyst,
        is_active=True,
        created_at=now,
        updated_at=now,
    )
    viewer = UserTable(
        id="00000000-0000-0000-0000-000000000003",
        name="Seed Viewer",
        email="viewer@example.com",
        role=Role.viewer,
        is_active=True,
        created_at=now,
        updated_at=now,
    )

    today = date.today()
    records = [
        FinancialRecordTable(
            id="10000000-0000-0000-0000-000000000001",
            user_id=admin.id,
            amount=5000.0,
            record_type=RecordType.income,
            category="sales",
            record_date=today - timedelta(days=3),
            notes="Seed revenue",
            created_at=now,
            updated_at=now,
        ),
        FinancialRecordTable(
            id="10000000-0000-0000-0000-000000000002",
            user_id=analyst.id,
            amount=1200.0,
            record_type=RecordType.expense,
            category="operations",
            record_date=today - timedelta(days=2),
            notes="Seed operations cost",
            created_at=now,
            updated_at=now,
        ),
        FinancialRecordTable(
            id="10000000-0000-0000-0000-000000000003",
            user_id=viewer.id,
            amount=800.0,
            record_type=RecordType.expense,
            category="marketing",
            record_date=today - timedelta(days=1),
            notes="Seed campaign spend",
            created_at=now,
            updated_at=now,
        ),
    ]

    db.add_all([admin, analyst, viewer, *records])
    db.commit()
