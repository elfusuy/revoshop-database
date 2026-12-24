"""Menampilkan relasi many-to-many order <-> product lewat SQLAlchemy.
Data berasal dari sql/seed.sql (21 baris di tabel order_items).

Jalankan dari root project:  python -m scripts.show_many_to_many
"""
from app import create_app
from app.models import Order, Product

app = create_app()
with app.app_context():
    print("== Setiap order dan produk di dalamnya ==")
    for order in Order.query.order_by(Order.order_id):
        names = [p.product_name for p in order.products]
        print(
            f"Order {order.order_id} ({order.user.username}, {order.status}): "
            f"{len(names)} produk -> {names}"
        )

    print("\n== Produk yang muncul di lebih dari 1 order ==")
    for product in Product.query.order_by(Product.product_id):
        if len(product.orders) > 1:
            print(f"{product.product_name}: order {[o.order_id for o in product.orders]}")
