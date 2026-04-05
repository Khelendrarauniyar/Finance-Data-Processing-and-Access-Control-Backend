from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.db_models import FinancialRecordTable, UserTable
from app.seed_data import seed_sample_data


def test_seed_sample_data_inserts_users_and_records() -> None:
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    try:
        seed_sample_data(db)
        assert db.query(UserTable).count() == 3
        assert db.query(FinancialRecordTable).count() == 3
    finally:
        db.close()
