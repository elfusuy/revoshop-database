from flask import Blueprint, jsonify

from app.extensions import db
from app.models import Product

products_bp = Blueprint("products", __name__)


@products_bp.get("/products")
def get_products():
    products = Product.query.order_by(Product.product_id).all()
    return jsonify([product.to_dict() for product in products]), 200


@products_bp.get("/products/<int:product_id>")
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product.to_dict()), 200