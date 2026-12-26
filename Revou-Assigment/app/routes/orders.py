from decimal import Decimal, InvalidOperation

from flask import Blueprint, jsonify, request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app import db
from app.models import Order, Product, User, order_items

orders_bp = Blueprint("orders", __name__)
VALID_STATUSES = {"pending", "paid", "processing", "shipped", "delivered", "cancelled"}


def order_with_items(order):
    return order.to_dict(include_items=True)


@orders_bp.post("/orders")
def create_order():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Body harus berupa JSON object"}), 400
    if not data.get("user_id") or not data.get("shipping_address"):
        return jsonify({"error": "user_id dan shipping_address wajib diisi"}), 400
    items = data.get("items")
    if not isinstance(items, list) or not items:
        return jsonify({"error": "items harus berupa daftar minimal satu produk"}), 400
    if db.session.get(User, data["user_id"]) is None:
        return jsonify({"error": "User tidak ditemukan"}), 404
    order_number = data.get("order_number") or f"RS-{Order.query.count() + 1:06d}"
    status = data.get("status", "pending")
    if status not in VALID_STATUSES:
        return jsonify({"error": "status pesanan tidak valid"}), 400
    order = Order(order_number=order_number, user_id=data["user_id"],
                  shipping_address=data["shipping_address"], status=status)
    db.session.add(order)
    try:
        db.session.flush()
        seen = set()
        for item in items:
            if not isinstance(item, dict):
                raise ValueError("format item tidak valid")
            product_id = item.get("product_id")
            product = db.session.get(Product, product_id) if product_id else None
            quantity = int(item.get("quantity", 0))
            if product is None or quantity < 1 or product_id in seen:
                raise ValueError("produk atau jumlah tidak valid")
            seen.add(product_id)
            unit_price = Decimal(str(item.get("unit_price", product.price)))
            if unit_price < 0:
                raise ValueError("harga item tidak valid")
            db.session.execute(order_items.insert().values(order_id=order.order_id,
                product_id=product.product_id, quantity=quantity, unit_price=unit_price))
        db.session.commit()
    except (ValueError, TypeError, InvalidOperation):
        db.session.rollback()
        return jsonify({"error": "Setiap item harus memiliki product_id dan quantity valid"}), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Pesanan tidak valid atau order_number sudah digunakan"}), 409
    return jsonify(order_with_items(order)), 201


@orders_bp.get("/orders")
def list_orders():
    user_id = request.args.get("user_id", type=int)
    if user_id is None:
        return jsonify({"error": "Kirim user_id sebagai query parameter, contoh /orders?user_id=1"}), 400
    if db.session.get(User, user_id) is None:
        return jsonify({"error": "User tidak ditemukan"}), 404
    rows = Order.query.filter_by(user_id=user_id).order_by(Order.order_id).all()
    return jsonify([order_with_items(row) for row in rows])


@orders_bp.get("/orders/<int:order_id>")
def get_order(order_id):
    row = db.session.get(Order, order_id)
    if row is None:
        return jsonify({"error": "Pesanan tidak ditemukan"}), 404
    return jsonify(order_with_items(row))


@orders_bp.put("/orders/<int:order_id>")
def update_order(order_id):
    row = db.session.get(Order, order_id)
    if row is None:
        return jsonify({"error": "Pesanan tidak ditemukan"}), 404
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Body harus berisi JSON object"}), 400
    if "status" in data:
        if data["status"] not in VALID_STATUSES:
            return jsonify({"error": "status pesanan tidak valid"}), 400
        row.status = data["status"]
    if "shipping_address" in data:
        if not isinstance(data["shipping_address"], str) or not data["shipping_address"].strip():
            return jsonify({"error": "shipping_address tidak boleh kosong"}), 400
        row.shipping_address = data["shipping_address"].strip()
    db.session.commit()
    return jsonify(order_with_items(row))


@orders_bp.delete("/orders/<int:order_id>")
def delete_order(order_id):
    row = db.session.get(Order, order_id)
    if row is None:
        return jsonify({"error": "Pesanan tidak ditemukan"}), 404
    db.session.execute(order_items.delete().where(order_items.c.order_id == order_id))
    db.session.delete(row)
    db.session.commit()
    return "", 204
