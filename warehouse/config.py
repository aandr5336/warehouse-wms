from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INSTANCE_DIR = BASE_DIR / "instance"


class Config:
    SECRET_KEY = "dev-warehouse-secret-key-change-in-prod"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{(INSTANCE_DIR / 'warehouse.db').as_posix()}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test-secret-key"
    SQLALCHEMY_DATABASE_URI = "sqlite://"
