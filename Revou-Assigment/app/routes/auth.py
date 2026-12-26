from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash

from app.models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/auth/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data.get("email") or not data.get("password"):
        return jsonify({"error": "email dan password wajib diisi"}), 400
    user = User.query.filter_by(email=data["email"].strip().lower()).first()
    if user is None or not check_password_hash(user.password_hash, data["password"]):
        return jsonify({"error": "Email atau password salah"}), 401
    return jsonify({"message": "Login berhasil", "user": user.to_dict()}), 200
