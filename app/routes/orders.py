from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Order, Product, User, order_items

orders_bp = Blueprint("orders", __name__)

VALID_STATUSES = ("pending", "paid", "shipped", "completed", "cancelled")
ACTIVE_STATUSES = ("pending", "paid", "shipped")  # stok sedang "dipegang" order ini
FINAL_STATUSES = ("completed", "cancelled")  # order sudah selesai, tidak boleh diubah


def get_current_user():
    """'User yang sedang login' versi sederhana CP3: client mengirim user_id
    (lewat ?user_id=... atau di body JSON). Hasil: (user, response_error)."""
    raw = request.args.get("user_id")
    if raw is None:
        body = request.get_json(silent=True)
        if isinstance(body, dict):
            raw = body.get("user_id")

    if raw is None:
        return None, (jsonify({"error": "user_id wajib diisi"}), 400)
    if isinstance(raw, bool) or not (
        isinstance(raw, int) or (isinstance(raw, str) and raw.isdigit())
    ):
        return None, (jsonify({"error": "user_id harus berupa angka"}), 400)

    user = db.session.get(User, int(raw))
    if user is None:
        return None, (jsonify({"error": "User not found"}), 404)
    return user, None


def get_own_order(order_id, user):
    """Ambil order milik user. Hasil: (order, response_error)."""
    order = db.session.get(Order, order_id)
    if order is None:
        return None, (jsonify({"error": "Order not found"}), 404)
    if order.user_id != user.id:
        return None, (jsonify({"error": "Order ini bukan milik user tersebut"}), 403)
    return order, None


def serialize_order(order):
    rows = db.session.execute(
        db.select(order_items.c.quantity, order_items.c.unit_price, Product)
        .join(Product, Product.product_id == order_items.c.product_id)
        .where(order_items.c.order_id == order.order_id)
        .order_by(order_items.c.order_item_id)
    ).all()
    items = [
        {
            "product_id": product.product_id,
            "product_name": product.product_name,
            "quantity": quantity,
            "unit_price": float(unit_price),
            "subtotal": float(unit_price * quantity),
        }
        for quantity, unit_price, product in rows
    ]
    return {
        "order_id": order.order_id,
        "user_id": order.user_id,
        "order_date": order.order_date.isoformat() if order.order_date else None,
        "status": order.status,
        "shipping_address": order.shipping_address,
        "total_amount": float(order.total_amount),
        "items": items,
    }


def restore_stock(order_id):
    """Kembalikan stok barang dari sebuah order (dipakai saat batal / hapus)."""
    rows = db.session.execute(
        db.select(order_items.c.product_id, order_items.c.quantity).where(
            order_items.c.order_id == order_id
        )
    ).all()
    for product_id, quantity in rows:
        product = db.session.get(Product, product_id)
        if product is not None:
            product.stock_quantity += quantity


@orders_bp.post("/orders")
def create_order():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Body harus berupa JSON"}), 400

    user, error = get_current_user()
    if error:
        return error

    address = data.get("shipping_address")
    if not isinstance(address, str) or not address.strip():
        return jsonify({"error": "shipping_address wajib diisi"}), 400

    items = data.get("items")
    if not isinstance(items, list) or not items:
        return jsonify({"error": "items wajib diisi (minimal 1 produk)"}), 400

    wanted = {}  # product_id -> quantity
    for item in items:
        if not isinstance(item, dict):
            return jsonify({"error": "Setiap item harus berupa objek JSON"}), 400
        product_id = item.get("product_id")
        quantity = item.get("quantity")
        if isinstance(product_id, bool) or not isinstance(product_id, int):
            return jsonify({"error": "product_id pada item harus berupa angka"}), 400
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            return jsonify({"error": "quantity harus bilangan bulat lebih dari 0"}), 400
        if product_id in wanted:
            return jsonify({"error": f"product_id {product_id} muncul lebih dari sekali"}), 400
        wanted[product_id] = quantity

    # Periksa semua produk dan stok sebelum ada yang diubah
    products = {}
    for product_id, quantity in wanted.items():
        product = db.session.get(Product, product_id, with_for_update=True)
        if product is None:
            return jsonify({"error": f"Product {product_id} tidak ditemukan"}), 404
        if product.stock_quantity < quantity:
            return (
                jsonify(
                    {
                        "error": f"Stok {product.product_name} tidak cukup "
                        f"(tersedia {product.stock_quantity})"
                    }
                ),
                409,
            )
        products[product_id] = product

    order = Order(user_id=user.id, shipping_address=address.strip(), status="pending")
    db.session.add(order)
    try:
        db.session.flush()  # supaya order_id sudah terbentuk

        total = 0
        rows = []
        for product_id, quantity in wanted.items():
            product = products[product_id]
            product.stock_quantity -= quantity  # stok berkurang
            total += product.price * quantity
            rows.append(
                {
                    "order_id": order.order_id,
                    "product_id": product_id,
                    "quantity": quantity,
                    "unit_price": product.price,  # harga saat dibeli dibekukan
                }
            )
        db.session.execute(order_items.insert(), rows)
        order.total_amount = total
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Data order tidak valid"}), 400

    return jsonify({"message": "Order berhasil dibuat", "order": serialize_order(order)}), 201


@orders_bp.get("/orders")
def get_orders():
    user, error = get_current_user()
    if error:
        return error
    orders = (
        Order.query.filter_by(user_id=user.id)
        .order_by(Order.order_date.desc(), Order.order_id.desc())
        .all()
    )
    return jsonify([serialize_order(order) for order in orders]), 200


@orders_bp.get("/orders/<int:order_id>")
def get_order(order_id):
    user, error = get_current_user()
    if error:
        return error
    order, error = get_own_order(order_id, user)
    if error:
        return error
    return jsonify(serialize_order(order)), 200


@orders_bp.put("/orders/<int:order_id>")
def update_order(order_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Body harus berupa JSON"}), 400

    user, error = get_current_user()
    if error:
        return error
    order, error = get_own_order(order_id, user)
    if error:
        return error

    if "status" not in data and "shipping_address" not in data:
        return jsonify({"error": "Kirim minimal satu field: status atau shipping_address"}), 400

    if order.status in FINAL_STATUSES:
        return (
            jsonify({"error": f"Order berstatus {order.status} tidak bisa diubah"}),
            409,
        )

    if "shipping_address" in data:
        address = data["shipping_address"]
        if not isinstance(address, str) or not address.strip():
            return jsonify({"error": "shipping_address tidak boleh kosong"}), 400
        order.shipping_address = address.strip()

    if "status" in data:
        status = data["status"]
        if status not in VALID_STATUSES:
            return (
                jsonify({"error": f"status harus salah satu dari: {', '.join(VALID_STATUSES)}"}),
                400,
            )
        if status == "cancelled":
            restore_stock(order.order_id)  # order batal -> stok dikembalikan
        order.status = status

    db.session.commit()
    return jsonify({"message": "Order berhasil diubah", "order": serialize_order(order)}), 200


@orders_bp.delete("/orders/<int:order_id>")
def delete_order(order_id):
    user, error = get_current_user()
    if error:
        return error
    order, error = get_own_order(order_id, user)
    if error:
        return error

    # Hanya order yang belum diproses (pending) atau sudah dibatalkan yang boleh dihapus
    if order.status not in ("pending", "cancelled"):
        return (
            jsonify(
                {
                    "error": f"Order berstatus {order.status} tidak bisa dihapus. "
                    "Batalkan dulu lewat PUT jika masih berjalan"
                }
            ),
            409,
        )

    if order.status == "pending":
        restore_stock(order.order_id)  # stok yang tadi dipesan dikembalikan
    db.session.execute(order_items.delete().where(order_items.c.order_id == order.order_id))
    db.session.delete(order)
    db.session.commit()
    return jsonify({"message": "Order berhasil dihapus"}), 200
