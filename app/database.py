from __future__ import annotations

from contextlib import contextmanager

from flask import current_app, has_app_context
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    session_factory = SessionLocal
    if has_app_context():
        session_factory = current_app.config.get("SESSION_FACTORY", SessionLocal) or SessionLocal

    @contextmanager
    def session_scope():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    return session_scope()
