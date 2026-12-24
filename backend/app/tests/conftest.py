import os
import secrets

import pytest
from fastapi.testclient import TestClient

os.environ["SECRET_KEY"] = secrets.token_urlsafe(48)
os.environ["DATABASE_URL"] = "sqlite://"


@pytest.fixture
def client(tmp_path):
    from app.core.config import Settings
    from app.db.base import Base
    from app.main import create_app

    settings = Settings(
        database_url=f"sqlite:///{tmp_path.as_posix()}/test.db",
        cors_origins="http://localhost:5173",
    )
    app = create_app(settings)
    with TestClient(app) as client:
        Base.metadata.create_all(app.state.engine)
        yield client
