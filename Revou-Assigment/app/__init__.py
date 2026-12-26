import os

from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

load_dotenv()

db = SQLAlchemy()
migrate = Migrate()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
    app.config["DEBUG"] = os.getenv("FLASK_DEBUG", "0").lower() in {"1", "true", "yes"}
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)

    from app import models
    from app.routes.products import products_bp
    from app.routes.users import users_bp
    from app.routes.categories import categories_bp
    from app.routes.orders import orders_bp
    from app.routes.auth import auth_bp

    app.register_blueprint(products_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(auth_bp)

    @app.get("/")
    def home():
        return {"message": "RevoShop API berjalan"}

    @app.get("/health/db")
    def database_health():
        from sqlalchemy import text

        db.session.execute(text("SELECT 1"))
        return jsonify({"database": "connected"})

    return app
