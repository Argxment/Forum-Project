import pytest

api = "/api/v1"
posts = api + "/posts"
users = api + "/users"


def account(client, name):
    data = {
        "username": name,
        "email": name + "@example.com",
        "password": "test-password",
    }
    response = client.post(api + "/auth/register", json=data)
    assert response.status_code == 201
    token = client.post(
        api + "/auth/login", json={"login": name, "password": data["password"]}
    ).json()["access_token"]
    return f"{users}/{response.json()['id']}", {"Authorization": f"Bearer {token}"}


@pytest.fixture
def people(client):
    return account(client, "alice"), account(client, "bobby")


def test_feed(client, people):
    (alice, owner), (_, other) = people
    for text in ("first", "second"):
        result = client.post(posts, json={"content": text}, headers=owner)
        assert result.status_code == 201
    url = f"{posts}/{result.json()['id']}"
    assert client.get(posts + "?limit=1&offset=1").json()[0]["content"] == "first"
    assert client.get(alice + "/posts").json()[0] == result.json()
    assert client.patch(url, json={"content": "bad"}, headers=other).status_code == 403
    assert client.delete(url, headers=other).status_code == 403
    assert (
        client.patch(url, json={"content": "changed"}, headers=owner).json()["content"]
        == "changed"
    )
    for _ in range(2):
        assert client.post(url + "/like", headers=other).status_code == 204
    assert client.get(url, headers=other).json()["is_liked"]
    assert not client.get(url).json()["is_liked"]
    assert client.get(url).json()["likes_count"] == 1
    assert client.delete(url + "/like", headers=other).status_code == 204
    assert client.get(url).json()["likes_count"] == 0
    assert client.delete(url, headers=owner).status_code == 204
    assert client.get(url).status_code == 404


def test_comments(client, people):
    (_, owner), (_, other) = people
    post = client.post(posts, json={"content": "Hello"}, headers=owner).json()
    url = f"{posts}/{post['id']}"
    comment = client.post(
        url + "/comments", json={"content": "Reply"}, headers=other
    ).json()
    assert client.get(url + "/comments").json() == [comment]
    assert client.get(url).json()["comments_count"] == 1
    path = f"{api}/comments/{comment['id']}"
    assert client.delete(path, headers=owner).status_code == 403
    assert client.delete(path, headers=other).status_code == 204
    assert client.get(url + "/comments").json() == []


def test_profiles(client, people):
    (alice, owner), (bob, other) = people
    response = client.patch(
        users + "/me", headers=owner, json={"display_name": "Wonderland", "bio": "Hi"}
    )
    assert response.json()["bio"] == "Hi"
    assert "email" not in client.get(alice).json()
    assert client.get(users + "/search?q=WONDER").json()[0]["username"] == "alice"
    assert client.get(users + "/search?q=%25").json() == []
    assert client.post(alice + "/follow", headers=owner).status_code == 400
    for _ in range(2):
        assert client.post(alice + "/follow", headers=other).status_code == 204
    assert client.get(alice, headers=other).json()["is_following"]
    assert client.get(alice).json()["followers_count"] == 1
    assert client.get(alice + "/followers").json()[0]["username"] == "bobby"
    assert client.get(bob + "/following").json()[0]["username"] == "alice"
    assert client.delete(alice + "/follow", headers=other).status_code == 204
    assert client.get(alice + "/followers").json() == []


def test_validation(client):
    assert client.get(posts).json() == []
    assert client.post(posts, json={"content": "Hi"}).status_code == 401
    assert client.get(posts + "?limit=101").status_code == 422
    assert client.get(posts + "/9999999999999999999999").status_code == 422
    _, headers = account(client, "alice")
    for data in [{"content": " "}, {"content": "Hi", "author_id": 2}]:
        assert client.post(posts, json=data, headers=headers).status_code == 422
    assert client.post(posts + "/999/like", headers=headers).status_code == 404
    assert (
        client.patch(
            users + "/me", json={"password_hash": "bad"}, headers=headers
        ).status_code
        == 422
    )
