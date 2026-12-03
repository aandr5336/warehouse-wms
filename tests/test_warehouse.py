from decimal import Decimal

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from warehouse import create_app
from warehouse.extensions import db
from warehouse.models import Product


@pytest.fixture()
def app():
    application = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "pytest-secret-key",
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
        }
    )
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def runner(app):
    return app.test_cli_runner()


def test_empty_warehouse_renders_200_and_empty_message(client):
    resp = client.get("/products")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Склад порожній" in html
    assert "<table>" not in html


def test_product_displayed_with_two_decimal_places(app, client):
    with app.app_context():
        db.session.add(
            Product(
                name="Куртка Вітровка",
                brand="Nike",
                size="L",
                color="Синій",
                price=Decimal("1499.9"),
            )
        )
        db.session.commit()

    resp = client.get("/products")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Куртка Вітровка" in html
    assert "1499.90" in html


def test_post_replenish_creates_records_and_redirects_prg(app, client):
    resp = client.post("/replenish/5")
    assert resp.status_code in (302, 303)
    assert resp.headers["Location"].endswith("/products")

    with app.app_context():
        count = db.session.scalar(select(func.count(Product.id)))
        assert count == 5

    follow_resp = client.get(resp.headers["Location"])
    assert "Додано 5 нових записів" in follow_resp.get_data(as_text=True)


def test_get_replenish_returns_405_and_does_not_modify_db(app, client):
    resp = client.get("/replenish/5")
    assert resp.status_code == 405

    with app.app_context():
        count = db.session.scalar(select(func.count(Product.id)))
        assert count == 0


def test_replenish_bounds_0_101_and_negative_1(client):
    resp_zero = client.post("/replenish/0")
    assert resp_zero.status_code == 400

    resp_too_many = client.post("/replenish/101")
    assert resp_too_many.status_code == 400

    # Стандартний Werkzeug IntegerConverter (<int:count>) приймає лише невід'ємні цілі числа,
    # тому /replenish/-1 не збігається з маршрутом і роутер повертає 404 ще до виклику view.
    resp_negative = client.post("/replenish/-1")
    assert resp_negative.status_code == 404


def test_xss_script_tag_is_escaped_in_template(app, client):
    with app.app_context():
        db.session.add(
            Product(
                name="<script>alert(1)</script>",
                brand="Zara",
                size="M",
                color="Білий",
                price=Decimal("899.00"),
            )
        )
        db.session.commit()

    resp = client.get("/products")
    html = resp.get_data(as_text=True)
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html


def test_api_products_price_is_string_and_cyrillic_not_escaped(app, client):
    with app.app_context():
        p = Product(
            name="Футболка Базова",
            brand="Adidas",
            size="M",
            color="Чорний",
            price=Decimal("49.90"),
        )
        db.session.add(p)
        db.session.commit()
        product_id = p.id

    list_resp = client.get("/api/products")
    assert list_resp.status_code == 200
    assert list_resp.is_json
    raw_text = list_resp.get_data(as_text=True)
    assert "Футболка Базова" in raw_text
    assert "\\u0424" not in raw_text

    data = list_resp.get_json()
    assert len(data) == 1
    assert isinstance(data[0]["price"], str)
    assert data[0]["price"] == "49.90"

    detail_resp = client.get(f"/api/products/{product_id}")
    assert detail_resp.status_code == 200
    assert detail_resp.get_json()["price"] == "49.90"


def test_api_missing_product_returns_json_404(client):
    resp = client.get("/api/products/99999")
    assert resp.status_code == 404
    assert resp.is_json
    payload = resp.get_json()
    assert payload is not None
    assert "error" in payload or "message" in payload


def test_seed_cli_twice_creates_only_10_and_reset_recreates(app, runner):
    first = runner.invoke(args=["seed"])
    assert first.exit_code == 0

    second = runner.invoke(args=["seed"])
    assert second.exit_code == 0

    with app.app_context():
        count = db.session.scalar(select(func.count(Product.id)))
        assert count == 10

    reset_run = runner.invoke(args=["seed", "--reset"])
    assert reset_run.exit_code == 0
    with app.app_context():
        count_after_reset = db.session.scalar(select(func.count(Product.id)))
        assert count_after_reset == 10


def test_test_config_overrides_prefixed_env_var(monkeypatch):
    monkeypatch.setenv("FLASK_SQLALCHEMY_DATABASE_URI", "sqlite:///wrong_real_db.sqlite3")
    isolated_app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test",
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
        }
    )
    assert isolated_app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite://"


def test_search_and_whitelist_sorting(app, client):
    with app.app_context():
        db.session.add_all(
            [
                Product(name="Футболка Літня", brand="Puma", size="S", color="Білий", price=Decimal("500.00")),
                Product(name="Куртка Зимова", brand="Nike", size="L", color="Чорний", price=Decimal("4200.00")),
                Product(name="Куртка Весняна", brand="Zara", size="M", color="Сірий", price=Decimal("2100.00")),
            ]
        )
        db.session.commit()

    # Пошук ?q=Куртка та сортування ?sort=-price
    resp = client.get("/products?q=Куртка&sort=-price")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Куртка Зимова" in html
    assert "Куртка Весняна" in html
    assert "Футболка Літня" not in html
    assert html.index("Куртка Зимова") < html.index("Куртка Весняна")

    # Невідомий sort не дає 500, а безпечно повертає сортування за замовчуванням
    bad_sort_resp = client.get("/products?sort=DROP_TABLE_products")
    assert bad_sort_resp.status_code == 200


def test_pagination_preserves_q_and_sort(app, client):
    with app.app_context():
        db.session.add_all(
            [
                Product(
                    name=f"Куртка Модель {i:02d}",
                    brand="Nike",
                    size="M",
                    color="Чорний",
                    price=Decimal(f"{1000 + i}.00"),
                )
                for i in range(1, 26)
            ]
        )
        db.session.commit()

    page1 = client.get("/products?q=Куртка&sort=-price")
    assert page1.status_code == 200
    html1 = page1.get_data(as_text=True)
    assert "Сторінка 1 з 2" in html1
    assert "q=%D0%9A%D1%83%D1%80%D1%82%D0%BA%D0%B0" in html1 or "q=Куртка" in html1
    assert "sort=-price" in html1

    page2 = client.get("/products?page=2&q=Куртка&sort=-price")
    assert page2.status_code == 200
    assert "Сторінка 2 з 2" in page2.get_data(as_text=True)


def test_negative_price_violates_check_constraint(app):
    with app.app_context():
        db.session.add(
            Product(
                name="Шорти",
                brand="Nike",
                size="M",
                color="Синій",
                price=Decimal("-5.00"),
            )
        )
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()
