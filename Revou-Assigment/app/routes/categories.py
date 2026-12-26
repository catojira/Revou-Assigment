from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from app import db
from app.models import Category

categories_bp = Blueprint("categories", __name__)


@categories_bp.get("/categories")
def list_categories():
    rows = Category.query.order_by(Category.category_id).all()
    return jsonify([row.to_dict() for row in rows])


@categories_bp.post("/categories")
def create_category():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("name"), str) or not data["name"].strip():
        return jsonify({"error": "name wajib diisi sebagai teks"}), 400
    row = Category(name=data["name"].strip(), description=data.get("description"))
    db.session.add(row)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Nama kategori sudah digunakan"}), 409
    return jsonify(row.to_dict()), 201


@categories_bp.get("/categories/<int:category_id>")
def get_category(category_id):
    row = db.session.get(Category, category_id)
    if row is None:
        return jsonify({"error": "Kategori tidak ditemukan"}), 404
    return jsonify(row.to_dict(include_products=True))


@categories_bp.put("/categories/<int:category_id>")
def update_category(category_id):
    row = db.session.get(Category, category_id)
    if row is None:
        return jsonify({"error": "Kategori tidak ditemukan"}), 404
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Body harus berisi JSON object"}), 400
    if "name" in data:
        if not isinstance(data["name"], str) or not data["name"].strip():
            return jsonify({"error": "name tidak boleh kosong"}), 400
        row.name = data["name"].strip()
    if "description" in data:
        row.description = data["description"]
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Nama kategori sudah digunakan"}), 409
    return jsonify(row.to_dict(include_products=True))


@categories_bp.delete("/categories/<int:category_id>")
def delete_category(category_id):
    row = db.session.get(Category, category_id)
    if row is None:
        return jsonify({"error": "Kategori tidak ditemukan"}), 404
    if row.products:
        return jsonify({"error": "Kategori masih memiliki produk"}), 409
    db.session.delete(row)
    db.session.commit()
    return "", 204
