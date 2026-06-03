import os

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="session")
def client(tmp_path_factory) -> TestClient:
    database_file = tmp_path_factory.mktemp("data") / "test.db"
    os.environ["DATABASE_URL"] = f"sqlite:///{database_file}"
    os.environ["ENVIRONMENT"] = "test"
    os.environ["LOG_LEVEL"] = "WARNING"

    from app.main import create_app
    from app.database import Base, engine

    app = create_app()
    Base.metadata.create_all(bind=engine)

    return TestClient(app)
