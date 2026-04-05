from flask import Blueprint, jsonify

bp = Blueprint("health", __name__, url_prefix="/health")


@bp.get("")
def health_check():
    return jsonify({"status": "ok"})
