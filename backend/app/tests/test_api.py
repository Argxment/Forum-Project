from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_base():
    app = create_app(Settings(cors_origins="http://localhost:5173"))
    with TestClient(app) as client:
        assert client.get("/api/v1/health").json() == {"status": "ok"}
        assert client.get("/health").status_code == 404
        assert client.get("/docs").status_code == 200
        assert "/api/v1/health" in client.get("/openapi.json").json()["paths"]
        for origin, status in [
            ("http://localhost:5173", 200),
            ("https://other.example", 400),
        ]:
            response = client.options(
                "/api/v1/health",
                headers={
                    "Origin": origin,
                    "Access-Control-Request-Method": "GET",
                    "Access-Control-Request-Headers": "Authorization",
                },
            )
            assert response.status_code == status
