import random
from decimal import Decimal

from faker import Faker

from .models import Product

fake = Faker("uk_UA")

CLOTHING_NAMES = [
    "Футболка Базова",
    "Футболка Oversize",
    "Куртка Демісезонна",
    "Куртка Вітровка",
    "Джинси Класичні",
    "Джинси Straight",
    "Худі Флісове",
    "Сорочка Лляна",
    "Светр В'язаний",
    "Шорти Спортивні",
    "Світшот Бавовняний",
    "Жилет Утеплений",
    "Пальто Вовняне",
    "Спортивні штани",
]

BRANDS = [
    "Nike",
    "Adidas",
    "Puma",
    "Levi's",
    "Zara",
    "H&M",
    "New Balance",
    "The North Face",
    "Tommy Hilfiger",
    "Under Armour",
]

SIZES = ["XS", "S", "M", "L", "XL", "XXL", "30/32", "32/34"]

COLORS = [
    "Чорний",
    "Білий",
    "Сірий",
    "Синій",
    "Темно-синій",
    "Бежевий",
    "Хакі",
    "Зелений",
    "Бордовий",
    "Графітовий",
]


def generate_random_product() -> Product:
    """Генерує одну випадкову одиницю одягу (Варіант №2) з осмисленими даними."""
    whole = random.randint(450, 6900)
    cents = random.choice(["00", "50", "90", "99"])
    return Product(
        name=random.choice(CLOTHING_NAMES),
        brand=random.choice(BRANDS),
        size=random.choice(SIZES),
        color=random.choice(COLORS),
        price=Decimal(f"{whole}.{cents}"),
    )
