import os

os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from fastapi.testclient import TestClient

from app.db.database import Base, get_db
from app.main import app
from app.core.redis_client import redis_client


TEST_DATABASE_URL = (
    "postgresql+psycopg2://admin:admin123@localhost:5432/todo_test_db"
)


engine = create_engine(TEST_DATABASE_URL)

TestingSessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

@pytest.fixture
def db_session():
    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client(db_session):

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
def clean_redis():
    # fresh rate-limit counters + empty cache for every test
    redis_client.flushdb()