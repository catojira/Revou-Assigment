import os

from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

load_dotenv()

db = SQLAlchemy()
migrate = Migrate()


def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if not app.config["SQLALCHEMY_DATABASE_URI"]:
        raise RuntimeError("DATABASE_URL belum diatur. Buat file .env dari .env.example.")

    db.init_app(app)
    migrate.init_app(app, db)

    from app import models
    from app.routes.products import products_bp
    from app.routes.users import users_bp
    from app.routes.api import api_bp

    app.register_blueprint(products_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(api_bp)

    @app.get("/")
    def home():
        return {"message": "RevoShop API berjalan"}

    @app.get("/health/db")
    def database_health():
        from sqlalchemy import text

        db.session.execute(text("SELECT 1"))
        return jsonify({"database": "connected"})

    return app
