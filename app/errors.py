from flask import Flask, jsonify
from pydantic import ValidationError
from werkzeug.exceptions import HTTPException


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(HTTPException)
    def http_error_handler(exc: HTTPException):
        response = jsonify({"detail": exc.description})
        response.status_code = exc.code or 500
        return response

    @app.errorhandler(ValidationError)
    def validation_error_handler(exc: ValidationError):
        response = jsonify({"detail": exc.errors()})
        response.status_code = 422
        return response
