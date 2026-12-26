from decimal import Decimal, InvalidOperation

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from app import db
from app.models import Product

products_bp = Blueprint("products", __name__)


def validate_product(data, partial=False):
    required = ("category_id", "sku", "name", "price")
    if not partial:
        missing = [key for key in required if data.get(key) is None or data.get(key) == ""]
        if missing:
            return None, {"error": "Field wajib belum diisi", "fields": missing}
    result = {}
    for key in ("category_id", "sku", "name", "description", "stock_quantity", "is_active"):
        if key in data:
            result[key] = data[key]
    if "price" in data:
        try:
            result["price"] = Decimal(str(data["price"]))
        except (InvalidOperation, ValueError):
            return None, {"error": "price harus berupa angka"}
        if result["price"] < 0:
            return None, {"error": "price tidak boleh negatif"}
    if "category_id" in data:
        try:
            result["category_id"] = int(data["category_id"])
        except (ValueError, TypeError):
            return None, {"error": "category_id harus berupa angka"}
        if result["category_id"] < 1:
            return None, {"error": "category_id harus lebih besar dari 0"}
    if "stock_quantity" in data:
        try:
            result["stock_quantity"] = int(data["stock_quantity"])
        except (ValueError, TypeError):
            return None, {"error": "stock_quantity harus berupa bilangan bulat"}
        if result["stock_quantity"] < 0:
            return None, {"error": "stock_quantity tidak boleh negatif"}
    for key in ("sku", "name"):
        if key in result:
            if not isinstance(result[key], str) or not result[key].strip():
                return None, {"error": f"{key} tidak boleh kosong"}
            result[key] = result[key].strip()
    if "is_active" in result and not isinstance(result["is_active"], bool):
        return None, {"error": "is_active harus bernilai true atau false"}
    return result, None


@products_bp.get("/products")
def list_products():
    products = Product.query.order_by(Product.product_id).all()
    return jsonify([product.to_dict() for product in products])


@products_bp.post("/products")
def create_product():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Body harus berupa JSON object"}), 400
    values, error = validate_product(data)
    if error:
        return jsonify(error), 400
    product = Product(**values)
    db.session.add(product)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "SKU harus unik dan category_id harus menunjuk kategori yang ada"}), 409
    return jsonify(product.to_dict()), 201


@products_bp.get("/products/<int:product_id>")
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Produk tidak ditemukan"}), 404
    return jsonify(product.to_dict())


@products_bp.put("/products/<int:product_id>")
def update_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Produk tidak ditemukan"}), 404
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Body harus berisi JSON object"}), 400
    values, error = validate_product(data, partial=True)
    if error:
        return jsonify(error), 400
    for key, value in values.items():
        setattr(product, key, value)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "SKU harus unik dan category_id harus menunjuk kategori yang ada"}), 409
    return jsonify(product.to_dict())


@products_bp.delete("/products/<int:product_id>")
def delete_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Produk tidak ditemukan"}), 404
    active_statuses = {"pending", "paid", "processing", "shipped"}
    active_order = next((order for order in product.orders if order.status in active_statuses), None)
    if active_order:
        return jsonify({"error": "Produk masih terhubung dengan pesanan aktif"}), 409
    if product.orders:
        # Keep historical order details and avoid ORM deleting association rows implicitly.
        return jsonify({"error": "Produk memiliki riwayat pesanan dan tidak dapat dihapus"}), 409
    db.session.delete(product)
    db.session.commit()
    return "", 204
