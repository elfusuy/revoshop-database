from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash

from app.extensions import db
from app.models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/auth/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Body harus berupa JSON"}), 400

    email = data.get("email")
    password = data.get("password")
    if not isinstance(email, str) or not email.strip() or not isinstance(password, str) or not password:
        return jsonify({"error": "Field wajib diisi: email, password"}), 400

    user = User.query.filter_by(email=email.strip().lower()).first()
    # Pesan sengaja sama untuk email salah maupun password salah,
    # supaya orang tidak bisa menebak email mana yang terdaftar.
    if user is None or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Email atau password salah"}), 401

    # Versi sederhana tugas CP3: tidak ada token, client cukup menyimpan user id
    return jsonify({"message": "Login berhasil", "user": user.to_dict()}), 200
