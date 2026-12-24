from app.extensions import db


order_items = db.Table(
    "order_items",
    db.Column("order_item_id", db.Integer, primary_key=True),
    db.Column(
        "order_id",
        db.Integer,
        db.ForeignKey("orders.order_id", ondelete="CASCADE"),
        nullable=False,
    ),
    db.Column(
        "product_id", db.Integer, db.ForeignKey("products.product_id"), nullable=False
    ),
    db.Column("quantity", db.Integer, nullable=False),
    db.Column("unit_price", db.Numeric(12, 2), nullable=False),
    db.UniqueConstraint("order_id", "product_id", name="order_items_order_id_product_id_key"),
    db.CheckConstraint("quantity > 0", name="order_items_quantity_check"),
    db.CheckConstraint("unit_price >= 0", name="order_items_unit_price_check"),
)


class Order(db.Model):
    __tablename__ = "orders"
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('pending', 'paid', 'shipped', 'completed', 'cancelled')",
            name="orders_status_check",
        ),
        db.CheckConstraint("total_amount >= 0", name="orders_total_amount_check"),
    )

    order_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    order_date = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
    status = db.Column(db.String(20), nullable=False, server_default="pending")
    shipping_address = db.Column(db.Text, nullable=False)
    total_amount = db.Column(db.Numeric(12, 2), nullable=False, server_default="0")

    user = db.relationship("User", backref="orders")

    products = db.relationship("Product", secondary=order_items, backref="orders")