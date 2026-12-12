from flask import Blueprint, jsonify

products_bp = Blueprint("products", __name__)

# Checkpoint 2 rubric asks these two warm-up routes to use hardcoded JSON data.
PRODUCTS = [
    {"id": 1, "sku": "ELEC-001", "name": "Wireless Mouse", "description": "Mouse nirkabel untuk kerja sehari-hari", "price": 185000.0, "stock_quantity": 24, "category": "Electronics"},
    {"id": 2, "sku": "ELEC-002", "name": "USB-C Hub 6-in-1", "description": "Hub USB-C dengan HDMI dan port USB", "price": 425000.0, "stock_quantity": 12, "category": "Electronics"},
    {"id": 3, "sku": "ELEC-003", "name": "Bluetooth Headphones", "description": "Headphone nirkabel dengan mikrofon", "price": 579000.0, "stock_quantity": 8, "category": "Electronics"},
    {"id": 4, "sku": "HOME-001", "name": "Stainless Water Bottle", "description": "Botol minum 600 ml", "price": 99000.0, "stock_quantity": 40, "category": "Home & Living"},
    {"id": 5, "sku": "HOME-002", "name": "Desk Lamp", "description": "Lampu meja LED dengan tiga tingkat cahaya", "price": 215000.0, "stock_quantity": 15, "category": "Home & Living"},
    {"id": 6, "sku": "BOOK-001", "name": "Belajar SQL dari Dasar", "description": "Buku pengantar SQL untuk pemula", "price": 125000.0, "stock_quantity": 18, "category": "Books"},
    {"id": 7, "sku": "BOOK-002", "name": "Cerita dari Nusantara", "description": "Kumpulan cerita pendek Indonesia", "price": 89000.0, "stock_quantity": 22, "category": "Books"},
    {"id": 8, "sku": "SPORT-001", "name": "Yoga Mat", "description": "Matras yoga antiselip", "price": 249000.0, "stock_quantity": 10, "category": "Sports"},
]


@products_bp.get("/products")
def get_products():
    return jsonify(PRODUCTS)


@products_bp.get("/products/<int:product_id>")
def get_product(product_id):
    product = next((item for item in PRODUCTS if item["id"] == product_id), None)
    if product is None:
        return jsonify({"error": "Produk tidak ditemukan"}), 404
    return jsonify(product)
