from flask import Flask

from app import models  # noqa: F401
from app.extensions import db, migrate
from app.routes.auth import auth_bp
from app.routes.categories import categories_bp
from app.routes.orders import orders_bp
from app.routes.products import products_bp
from app.routes.users import users_bp
from config import Config


def create_app(config_object=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_object is not None:
        app.config.from_object(config_object)

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(auth_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(users_bp)
    return app