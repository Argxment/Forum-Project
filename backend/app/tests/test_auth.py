from datetime import UTC, datetime, timedelta

import jwt
import pytest
from sqlalchemy.orm import Session

from app.models.user import User

account = {
    "email": "Test@example.com",
    "username": "Alice",
    "password": "test-password",
}
base = "/api/v1/auth"


@pytest.mark.parametrize("login", ["ALICE", "test@example.com"])
def test_account(client, login):
    response = client.post(f"{base}/register", json=account)
    assert response.status_code == 201
    assert "password" not in response.text
    with Session(client.app.state.engine) as db:
        user = db.get(User, response.json()["id"])
        assert user.password_hash.startswith("$argon2id$")
    token = client.post(
        f"{base}/login", json={"login": login, "password": account["password"]}
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get(f"{base}/me", headers=headers).json() == response.json()
    with Session(client.app.state.engine) as db:
        db.delete(db.get(User, response.json()["id"]))
        db.commit()
    assert client.get(f"{base}/me", headers=headers).status_code == 401


def test_invalid_credentials(client):
    client.post(f"{base}/register", json=account)
    for changes in [{"username": "Other"}, {"email": "other@example.org"}]:
        assert (
            client.post(f"{base}/register", json=account | changes).status_code == 409
        )
    invalid = client.post(f"{base}/register", json=account | {"password": "short"})
    assert invalid.status_code == 422
    assert "short" not in invalid.text
    assert (
        client.post(
            f"{base}/login", json={"login": "Alice", "password": "wrong"}
        ).status_code
        == 401
    )


def test_bearer(client):
    user = client.post(f"{base}/register", json=account).json()
    expired = jwt.encode(
        {"sub": str(user["id"]), "exp": datetime.now(UTC) - timedelta(minutes=1)},
        client.app.state.settings.secret_key.get_secret_value(),
        algorithm="HS256",
    )
    for headers in [
        {},
        {"Authorization": "Bearer invalid"},
        {"Authorization": f"Bearer {expired}"},
    ]:
        response = client.get(f"{base}/me", headers=headers)
        assert response.status_code == 401
        assert response.headers["WWW-Authenticate"] == "Bearer"
