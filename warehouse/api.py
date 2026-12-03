from flask import Blueprint, jsonify, request
from sqlalchemy import select

from .extensions import db
from .models import Product
from .schemas import product_schema, products_schema

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.app_errorhandler(404)
def handle_404(err):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Ресурс не знайдено"}), 404
    return err


@api_bp.get("/products")
def list_products():
    items = db.session.scalars(select(Product).order_by(Product.id)).all()
    return jsonify(products_schema.dump(items))


@api_bp.get("/products/<int:id>")
def get_product(id: int):
    product = db.session.get(Product, id)
    if product is None:
        return jsonify({"error": f"Товар з id={id} не знайдено"}), 404
    return jsonify(product_schema.dump(product))
