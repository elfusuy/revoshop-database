from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Category

categories_bp = Blueprint("categories", __name__)


def validate_category_data(data, category_id=None):
    """Periksa isian kategori. Hasil: (data_bersih, pesan_error, kode_http)."""
    name = data.get("category_name")
    if not isinstance(name, str) or not name.strip():
        return None, "category_name wajib diisi", 400
    name = name.strip()
    if len(name) > 100:
        return None, "category_name maksimal 100 karakter", 400

    description = data.get("description")
    if description is not None and not isinstance(description, str):
        return None, "description harus berupa teks", 400

    duplicate = Category.query.filter_by(category_name=name).first()
    if duplicate is not None and duplicate.category_id != category_id:
        return None, "Nama kategori sudah dipakai", 409

    return {"category_name": name, "description": description}, None, None


@categories_bp.get("/categories")
def get_categories():
    categories = Category.query.order_by(Category.category_id).all()
    return jsonify([category.to_dict() for category in categories]), 200


@categories_bp.get("/categories/<int:category_id>")
def get_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404
    return jsonify(category.to_dict(with_products=True)), 200


@categories_bp.post("/categories")
def create_category():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Body harus berupa JSON"}), 400

    clean, error, status = validate_category_data(data)
    if error:
        return jsonify({"error": error}), status

    category = Category(**clean)
    db.session.add(category)
    try:
        db.session.commit()
    except IntegrityError:  # dua request dengan nama sama masuk bersamaan
        db.session.rollback()
        return jsonify({"error": "Nama kategori sudah dipakai"}), 409

    return (
        jsonify({"message": "Category berhasil dibuat", "category": category.to_dict()}),
        201,
    )


@categories_bp.put("/categories/<int:category_id>")
def update_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Body harus berupa JSON"}), 400

    # Field yang tidak dikirim tetap memakai nilai lama
    merged = {
        "category_name": category.category_name,
        "description": category.description,
    }
    merged.update(data)

    clean, error, status = validate_category_data(merged, category_id=category_id)
    if error:
        return jsonify({"error": error}), status

    category.category_name = clean["category_name"]
    category.description = clean["description"]
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Nama kategori sudah dipakai"}), 409

    return (
        jsonify({"message": "Category berhasil diubah", "category": category.to_dict()}),
        200,
    )


@categories_bp.delete("/categories/<int:category_id>")
def delete_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404

    # Penjaga: kategori yang masih punya produk tidak boleh dihapus
    if category.products:
        return (
            jsonify({"error": "Category tidak bisa dihapus karena masih memiliki produk"}),
            409,
        )

    db.session.delete(category)
    db.session.commit()
    return jsonify({"message": "Category berhasil dihapus"}), 200
