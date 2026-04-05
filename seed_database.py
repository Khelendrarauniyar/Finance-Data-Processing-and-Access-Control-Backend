from __future__ import annotations

from app.database import SessionLocal
from app.main import create_app
from app.seed_data import seed_sample_data


def main() -> None:
    app = create_app()
    with app.app_context():
        session_factory = app.config.get("SESSION_FACTORY", SessionLocal) or SessionLocal
        db = session_factory()
        try:
            seed_sample_data(db)
            print("Seed data inserted.")
        finally:
            db.close()


if __name__ == "__main__":
    main()
