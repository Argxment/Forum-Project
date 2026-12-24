from io import BytesIO

from PIL import Image

from app.services import media
from app.tests.test_social import account


def test_post_media(client, tmp_path, monkeypatch):
    root = tmp_path / "media"
    monkeypatch.setattr(media, "ROOT", root)
    _, headers = account(client, "author")
    data = BytesIO()
    Image.new("RGB", (2, 2)).save(data, "PNG")
    good = ("files", ("photo.png", data.getvalue(), "image/png"))
    bad = ("files", ("fake.mp4", b"bad", "video/mp4"))
    url = "/api/v1/posts/with-media"
    form = {"content": "photo"}
    assert client.post(url, data=form, files=[good]).status_code == 401
    assert (
        client.post(url, data=form, files=[good, bad], headers=headers).status_code
        == 415
    )
    assert not list(root.iterdir())
    response = client.post(url, data=form, files=[good], headers=headers)
    assert response.status_code == 201, response.text
    post = response.json()
    assert client.get("/api/v1/posts").json()[0]["media"] == post["media"]
    path = "/api/v1/media/" + post["media"][0]
    part = client.get(path, headers={"Range": "bytes=0-3"})
    assert part.status_code == 206 and part.content == data.getvalue()[:4]
    assert (
        client.delete("/api/v1/posts/" + str(post["id"]), headers=headers).status_code
        == 204
    )
    assert client.get(path).status_code == 404
