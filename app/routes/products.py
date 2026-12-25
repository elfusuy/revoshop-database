from decimal import Decimal, InvalidOperation

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Category, Order, Product

products_bp = Blueprint("products", __name__)

# Order dengan status ini dianggap "masih berjalan" (belum selesai / dibatalkan)
ACTIVE_ORDER_STATUSES = ("pending", "paid", "shipped")


def validate_product_data(data):
    """Periksa isian produk. Hasil: (data_bersih, pesan_error)."""
    name = (data.get("product_name") or "").strip()
    if not name:
        return None, "product_name wajib diisi"
    if len(name) > 150:
        return None, "product_name maksimal 150 karakter"

    try:
        price = Decimal(str(data.get("price")))
    except InvalidOperation:
        return None, "price harus berupa angka"
    if not price.is_finite() or price < 0:
        return None, "price harus angka dan tidak boleh negatif"

    stock = data.get("stock_quantity", 0)
    if isinstance(stock, bool) or not isinstance(stock, int) or stock < 0:
        return None, "stock_quantity harus bilangan bulat dan tidak boleh negatif"

    category_id = data.get("category_id")
    if isinstance(category_id, bool) or not isinstance(category_id, int):
        return None, "category_id wajib diisi dan berupa angka"
    if db.session.get(Category, category_id) is None:
        return None, "Category tidak ditemukan"

    clean = {
        "product_name": name,
        "description": data.get("description"),
        "price": price,
        "stock_quantity": stock,
        "category_id": category_id,
    }
    return clean, None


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


@products_bp.post("/products")
def create_product():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Body harus berupa JSON"}), 400

    clean, error = validate_product_data(data)
    if error:
        return jsonify({"error": error}), 400

    product = Product(**clean)
    db.session.add(product)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Data produk tidak valid"}), 400

    return jsonify({"message": "Product berhasil dibuat", "product": product.to_dict()}), 201


@products_bp.put("/products/<int:product_id>")
def update_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Body harus berupa JSON"}), 400

    # Field yang tidak dikirim tetap memakai nilai lama
    merged = {
        "product_name": product.product_name,
        "description": product.description,
        "price": product.price,
        "stock_quantity": product.stock_quantity,
        "category_id": product.category_id,
    }
    merged.update(data)

    clean, error = validate_product_data(merged)
    if error:
        return jsonify({"error": error}), 400

    for field, value in clean.items():
        setattr(product, field, value)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Data produk tidak valid"}), 400

    return jsonify({"message": "Product berhasil diubah", "product": product.to_dict()}), 200


@products_bp.delete("/products/<int:product_id>")
def delete_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404

    # Penjaga: produk yang ada di order aktif tidak boleh dihapus
    has_active_order = (
        Order.query.filter(
            Order.products.any(Product.product_id == product_id),
            Order.status.in_(ACTIVE_ORDER_STATUSES),
        ).first()
        is not None
    )
    if has_active_order:
        return (
            jsonify({"error": "Product tidak bisa dihapus karena masih ada di order aktif"}),
            409,
        )

    db.session.delete(product)
    try:
        db.session.commit()
    except IntegrityError:  # produk masih tercatat di order lama (selesai/dibatalkan)
        db.session.rollback()
        return (
            jsonify({"error": "Product tidak bisa dihapus karena tercatat di riwayat order"}),
            409,
        )

    return jsonify({"message": "Product berhasil dihapus"}), 200
