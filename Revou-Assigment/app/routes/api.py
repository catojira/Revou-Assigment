"""Database-backed CRUD endpoints for learning and local Postman practice."""
from decimal import Decimal, InvalidOperation

from flask import Blueprint, jsonify, request
from sqlalchemy import select

from app import db
from app.models import Category, Order, Product, User, order_items, set_password

api_bp = Blueprint("api", __name__, url_prefix="/api")


def category_json(row):
    return {"id": row.category_id, "name": row.name, "description": row.description}


def product_json(row):
    return {"id": row.product_id, "category_id": row.category_id, "sku": row.sku,
            "name": row.name, "description": row.description,
            "price": float(row.price), "stock_quantity": row.stock_quantity,
            "is_active": row.is_active}


def order_json(row):
    items = db.session.execute(
        select(order_items.c.product_id, order_items.c.quantity, order_items.c.unit_price)
        .where(order_items.c.order_id == row.order_id)
    ).all()
    return {"id": row.order_id, "order_number": row.order_number, "user_id": row.user_id,
            "status": row.status, "shipping_address": row.shipping_address,
            "items": [{"product_id": i.product_id, "quantity": i.quantity,
                       "unit_price": float(i.unit_price)} for i in items]}


def user_json(row):
    return {"id": row.id, "first_name": row.first_name, "last_name": row.last_name,
            "username": row.username, "email": row.email, "phone": row.phone,
            "role": row.role, "created_at": row.created_at.isoformat() if row.created_at else None}


@api_bp.get("/users")
def list_users():
    return jsonify([user_json(x) for x in User.query.order_by(User.id).all()])


@api_bp.post("/users")
def create_user():
    data = request.get_json(silent=True) or {}
    required = ("first_name", "last_name", "username", "email", "password")
    if any(not data.get(key) for key in required):
        return jsonify({"error": "first_name, last_name, username, email, password wajib diisi"}), 400
    row = User(first_name=data["first_name"].strip(), last_name=data["last_name"].strip(),
               username=data["username"].strip(), email=data["email"].strip().lower(),
               phone=data.get("phone"), role="customer")
    set_password(row, data["password"])
    db.session.add(row)
    try: db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "User gagal dibuat; username atau email mungkin sudah digunakan"}), 409
    return jsonify(user_json(row)), 201


@api_bp.get("/users/<int:row_id>")
def get_api_user(row_id):
    row = db.session.get(User, row_id)
    return (jsonify(user_json(row)), 200) if row else (jsonify({"error": "User tidak ditemukan"}), 404)


@api_bp.patch("/users/<int:row_id>")
def update_api_user(row_id):
    row = db.session.get(User, row_id)
    if not row: return jsonify({"error": "User tidak ditemukan"}), 404
    data = request.get_json(silent=True) or {}
    for key in ("first_name", "last_name", "phone"):
        if key in data: setattr(row, key, data[key])
    if "username" in data: row.username = data["username"].strip()
    if "email" in data: row.email = data["email"].strip().lower()
    if data.get("password"): set_password(row, data["password"])
    try: db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "User gagal diperbarui; username atau email mungkin sudah digunakan"}), 409
    return jsonify(user_json(row))


@api_bp.delete("/users/<int:row_id>")
def delete_api_user(row_id):
    row = db.session.get(User, row_id)
    if not row: return jsonify({"error": "User tidak ditemukan"}), 404
    if row.orders: return jsonify({"error": "User memiliki pesanan; hapus pesanan terlebih dahulu"}), 409
    db.session.delete(row); db.session.commit()
    return "", 204


@api_bp.get("/categories")
def list_categories():
    return jsonify([category_json(x) for x in Category.query.order_by(Category.category_id).all()])


@api_bp.post("/categories")
def create_category():
    data = request.get_json(silent=True) or {}
    if not data.get("name"):
        return jsonify({"error": "name wajib diisi"}), 400
    row = Category(name=data["name"].strip(), description=data.get("description"))
    db.session.add(row)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Kategori gagal dibuat; pastikan namanya belum digunakan"}), 409
    return jsonify(category_json(row)), 201


@api_bp.get("/categories/<int:row_id>")
def get_category(row_id):
    row = db.session.get(Category, row_id)
    return (jsonify(category_json(row)), 200) if row else (jsonify({"error": "Kategori tidak ditemukan"}), 404)


@api_bp.patch("/categories/<int:row_id>")
def update_category(row_id):
    row = db.session.get(Category, row_id)
    if not row: return jsonify({"error": "Kategori tidak ditemukan"}), 404
    data = request.get_json(silent=True) or {}
    row.name = data.get("name", row.name).strip()
    row.description = data.get("description", row.description)
    try: db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Kategori gagal diperbarui; pastikan namanya unik"}), 409
    return jsonify(category_json(row))


@api_bp.delete("/categories/<int:row_id>")
def delete_category(row_id):
    row = db.session.get(Category, row_id)
    if not row: return jsonify({"error": "Kategori tidak ditemukan"}), 404
    if row.products: return jsonify({"error": "Kategori masih digunakan oleh produk"}), 409
    db.session.delete(row); db.session.commit()
    return "", 204


@api_bp.get("/products")
def list_db_products():
    return jsonify([product_json(x) for x in Product.query.order_by(Product.product_id).all()])


@api_bp.post("/products")
def create_product():
    data = request.get_json(silent=True) or {}
    required = ("category_id", "sku", "name", "price")
    if any(data.get(key) is None for key in required):
        return jsonify({"error": "category_id, sku, name, dan price wajib diisi"}), 400
    try: price = Decimal(str(data["price"]))
    except InvalidOperation: return jsonify({"error": "price harus berupa angka"}), 400
    row = Product(category_id=data["category_id"], sku=data["sku"].strip(), name=data["name"].strip(),
                  description=data.get("description"), price=price,
                  stock_quantity=data.get("stock_quantity", 0), is_active=data.get("is_active", True))
    db.session.add(row)
    try: db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Produk gagal dibuat; periksa category_id, SKU, dan nilainya"}), 400
    return jsonify(product_json(row)), 201


@api_bp.get("/products/<int:row_id>")
def get_db_product(row_id):
    row = db.session.get(Product, row_id)
    return (jsonify(product_json(row)), 200) if row else (jsonify({"error": "Produk tidak ditemukan"}), 404)


@api_bp.patch("/products/<int:row_id>")
def update_product(row_id):
    row = db.session.get(Product, row_id)
    if not row: return jsonify({"error": "Produk tidak ditemukan"}), 404
    data = request.get_json(silent=True) or {}
    for key in ("category_id", "sku", "name", "description", "stock_quantity", "is_active"):
        if key in data: setattr(row, key, data[key])
    if "price" in data:
        try: row.price = Decimal(str(data["price"]))
        except InvalidOperation: return jsonify({"error": "price harus berupa angka"}), 400
    try: db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Produk gagal diperbarui; periksa kategori, SKU, dan nilainya"}), 400
    return jsonify(product_json(row))


@api_bp.delete("/products/<int:row_id>")
def delete_product(row_id):
    row = db.session.get(Product, row_id)
    if not row: return jsonify({"error": "Produk tidak ditemukan"}), 404
    if row.orders: return jsonify({"error": "Produk sudah digunakan dalam pesanan"}), 409
    db.session.delete(row); db.session.commit()
    return "", 204


@api_bp.get("/orders")
def list_orders():
    return jsonify([order_json(x) for x in Order.query.order_by(Order.order_id).all()])


@api_bp.post("/orders")
def create_order():
    data = request.get_json(silent=True) or {}
    if not all(data.get(k) for k in ("order_number", "user_id", "shipping_address")):
        return jsonify({"error": "order_number, user_id, dan shipping_address wajib diisi"}), 400
    items = data.get("items", [])
    if not items: return jsonify({"error": "items minimal berisi satu produk"}), 400
    row = Order(order_number=data["order_number"], user_id=data["user_id"],
                shipping_address=data["shipping_address"], status=data.get("status", "pending"))
    db.session.add(row)
    try:
        db.session.flush()
        for item in items:
            product = db.session.get(Product, item.get("product_id"))
            quantity = int(item.get("quantity", 0))
            if product is None or quantity < 1: raise ValueError
            db.session.execute(order_items.insert().values(order_id=row.order_id,
                product_id=product.product_id, quantity=quantity,
                unit_price=item.get("unit_price", product.price)))
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Pesanan gagal dibuat; periksa user_id, nomor pesanan, dan items"}), 400
    return jsonify(order_json(row)), 201


@api_bp.get("/orders/<int:row_id>")
def get_order(row_id):
    row = db.session.get(Order, row_id)
    return (jsonify(order_json(row)), 200) if row else (jsonify({"error": "Pesanan tidak ditemukan"}), 404)


@api_bp.patch("/orders/<int:row_id>")
def update_order(row_id):
    row = db.session.get(Order, row_id)
    if not row: return jsonify({"error": "Pesanan tidak ditemukan"}), 404
    data = request.get_json(silent=True) or {}
    for key in ("status", "shipping_address"): 
        if key in data: setattr(row, key, data[key])
    db.session.commit()
    return jsonify(order_json(row))


@api_bp.delete("/orders/<int:row_id>")
def delete_order(row_id):
    row = db.session.get(Order, row_id)
    if not row: return jsonify({"error": "Pesanan tidak ditemukan"}), 404
    db.session.execute(order_items.delete().where(order_items.c.order_id == row_id))
    db.session.delete(row); db.session.commit()
    return "", 204
