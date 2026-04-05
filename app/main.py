from flask import Flask

from app.database import Base, SessionLocal, engine
from app.errors import register_error_handlers
from app.routers.dashboard import bp as dashboard_bp
from app.routers.health import bp as health_bp
from app.routers.records import bp as records_bp
from app.routers.users import bp as users_bp


def configure_app(app: Flask) -> None:
    app.config.setdefault("SESSION_FACTORY", SessionLocal)

    Base.metadata.create_all(bind=engine)
    register_error_handlers(app)
    app.register_blueprint(health_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(records_bp)
    app.register_blueprint(dashboard_bp)


def create_app() -> Flask:
    app = Flask(__name__)
    configure_app(app)
    return app


app = create_app()
