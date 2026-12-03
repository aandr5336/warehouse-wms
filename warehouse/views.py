from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import func, select

from .extensions import db
from .models import Product
from .services import generate_random_product

views_bp = Blueprint("views", __name__)

ALLOWED_SORTS = {
    "id": Product.id,
    "-id": Product.id.desc(),
    "name": Product.name,
    "-name": Product.name.desc(),
    "brand": Product.brand,
    "-brand": Product.brand.desc(),
    "price": Product.price,
    "-price": Product.price.desc(),
}


@views_bp.get("/")
def index():
    return redirect(url_for("views.products"))


@views_bp.get("/products")
def products():
    total_count = db.session.scalar(select(func.count(Product.id))) or 0

    q = request.args.get("q", "").strip()
    raw_sort = request.args.get("sort", "id")
    active_sort = raw_sort if raw_sort in ALLOWED_SORTS else "id"
    order_clause = ALLOWED_SORTS[active_sort]

    stmt = select(Product)
    if q:
        stmt = stmt.where(Product.name.icontains(q))

    filtered_count = (
        db.session.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    )

    stmt = stmt.order_by(order_clause, Product.id)
    pagination = db.paginate(stmt, per_page=20, error_out=False)

    return render_template(
        "products.html",
        products=pagination.items,
        pagination=pagination,
        total_count=total_count,
        filtered_count=filtered_count,
        q=q,
        sort=active_sort,
    )


@views_bp.post("/replenish/<int:count>")
def replenish(count: int):
    if not (1 <= count <= 100):
        return (
            "Помилка: кількість товарів (count) має бути в діапазоні від 1 до 100.",
            400,
        )

    new_items = [generate_random_product() for _ in range(count)]
    db.session.add_all(new_items)
    db.session.commit()

    flash(f"Додано {count} нових записів", "success")
    return redirect(url_for("views.products"))
