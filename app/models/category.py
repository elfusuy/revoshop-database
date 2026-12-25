from app.extensions import db


class Category(db.Model):
    __tablename__ = "categories"

    category_id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)

    def to_dict(self, with_products=False):
        data = {
            "category_id": self.category_id,
            "category_name": self.category_name,
            "description": self.description,
        }
        if with_products:
            data["products"] = [
                product.to_dict()
                for product in sorted(self.products, key=lambda p: p.product_id)
            ]
        return data
