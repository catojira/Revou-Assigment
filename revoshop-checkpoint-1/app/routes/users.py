from flask import Blueprint, jsonify, request

from app import db
from app.models import User, set_password

users_bp = Blueprint("users", __name__)


@users_bp.post("/users/register")
def register_user():
    data = request.get_json(silent=True) or {}
    required = ("first_name", "last_name", "username", "email", "password")
    missing = [field for field in required if not data.get(field)]
    if missing:
        return jsonify({"error": "Field wajib belum diisi", "fields": missing}), 400

    email = data["email"].strip().lower()
    username = data["username"].strip()
    if User.query.filter_by(email=email).first() or User.query.filter_by(username=username).first():
        return jsonify({"error": "Email atau username sudah digunakan"}), 409

    user = User(
        first_name=data["first_name"].strip(),
        last_name=data["last_name"].strip(),
        username=username,
        email=email,
        phone=data.get("phone"),
        role="customer",
    )
    set_password(user, data["password"])
    db.session.add(user)
    db.session.commit()
    return jsonify(user_to_dict(user)), 201


@users_bp.get("/users/<int:user_id>")
def get_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({"error": "Pengguna tidak ditemukan"}), 404
    return jsonify(user_to_dict(user))


def user_to_dict(user):
    return {
        "id": user.id,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "username": user.username,
        "email": user.email,
        "phone": user.phone,
        "role": user.role,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }
