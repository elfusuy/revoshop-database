from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models import User

users_bp = Blueprint("users", __name__)


@users_bp.post("/users")  # alamat resmi sesuai tugas CP3
@users_bp.post("/register")  # alamat lama CP2, tetap dipertahankan
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    phone_number = (data.get("phone_number") or "").strip() or None

    missing = [
        field
        for field, value in (("username", username), ("email", email), ("password", password))
        if not value
    ]
    if missing:
        return jsonify({"error": f"Field wajib diisi: {', '.join(missing)}"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email sudah terdaftar"}), 409

    user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password),  # password tidak pernah disimpan polos
        phone_number=phone_number,
    )
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:  # jaga-jaga kalau dua request dengan email sama masuk bersamaan
        db.session.rollback()
        return jsonify({"error": "Email sudah terdaftar"}), 409

    return jsonify({"message": "User berhasil dibuat", "user": user.to_dict()}), 201


@users_bp.get("/users/<int:user_id>")
def get_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user.to_dict()), 200
