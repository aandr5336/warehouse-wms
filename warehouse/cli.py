import click
from flask import Flask
from sqlalchemy import delete, func, select

from .extensions import db
from .models import Product
from .services import generate_random_product


def register_cli(app: Flask) -> None:
    @app.cli.command("seed")
    @click.option(
        "--reset",
        is_flag=True,
        help="Видалити всі наявні товари і створити 10 нових.",
    )
    def seed_command(reset: bool) -> None:
        """Заповнити склад початковими 10 одиницями товару."""
        if reset:
            db.session.execute(delete(Product))
            db.session.commit()

        existing_count = db.session.scalar(select(func.count(Product.id))) or 0
        if existing_count > 0:
            click.echo(
                f"Склад уже містить {existing_count} записів. "
                "Повторне дублювання пропущено (використайте --reset для перезапису)."
            )
            return

        items = [generate_random_product() for _ in range(10)]
        db.session.add_all(items)
        db.session.commit()
        click.echo("Додано 10 початкових товарів на склад.")
