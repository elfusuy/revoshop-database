from flask import Blueprint, jsonify

products_bp = Blueprint("products", __name__)

PRODUCTS = [
    {"id": 1, "name": "Kemeja Putih", "price": 150000},
    {"id": 2, "name": "Celana Jeans", "price": 250000},
    {"id": 3, "name": "Sepatu Sneakers", "price": 500000},
]


@products_bp.route("/products")
def get_products():
    return jsonify(PRODUCTS)


@products_bp.route("/products/<int:product_id>")
def get_product(product_id):
    for product in PRODUCTS:
        if product["id"] == product_id:
            return jsonify(product)
    return jsonify({"error": "Product not found"}), 404

