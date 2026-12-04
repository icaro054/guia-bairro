from io import BytesIO

import pytest
from werkzeug.datastructures import FileStorage

from app.extensions import socketio
from app.models.post import PostLike


def register(client, role="USER", email="member@example.com", name="Member"):
    data = {
        "name": name,
        "email": email,
        "password": "senha-segura",
        "role": role,
    }
    if role == "MERCHANT":
        data.update({
            "establishment_name": name + " Store",
            "category": "Restaurante",
            "address": "Rua Um",
            "phone": "555-0101",
            "opening_hours": "Todos os dias",
            "description": "Comida caseira no bairro",
        })
    response = client.post("/api/auth/register", json=data)
    assert response.status_code == 201
    return response.get_json()["user"]


def token_for(client, email):
    response = client.post(
        "/api/auth/login",
        json={"email": email, "password": "senha-segura"},
    )
    assert response.status_code == 200
    return response.get_json()["access_token"]


def headers(token):
    return {"Authorization": f"Bearer {token}"}


def png_upload():
    return (BytesIO(b"\x89PNG\r\n\x1a\n" + b"test-image"), "photo.png")


@pytest.fixture()
def mock_media(monkeypatch):
    monkeypatch.setattr(
        "app.services.post_service.upload_image",
        lambda _file: "https://cdn.example.test/post.png",
    )


def create_post(client, token):
    response = client.post(
        "/api/posts",
        headers=headers(token),
        data={"caption": "Postagem de teste", "image": png_upload()},
        content_type="multipart/form-data",
    )
    assert response.status_code == 201, response.get_json()
    return response.get_json()["post"]


def test_user_cannot_create_edit_or_delete_posts(client, mock_media):
    register(client, "USER", "member@example.com")
    register(client, "MERCHANT", "merchant@example.com", "Merchant")
    post = create_post(client, token_for(client, "merchant@example.com"))
    user_headers = headers(token_for(client, "member@example.com"))

    created = client.post(
        "/api/posts",
        headers=user_headers,
        data={"caption": "Unauthorized", "image": png_upload()},
        content_type="multipart/form-data",
    )
    updated = client.put(
        f"/api/posts/{post['id']}",
        headers=user_headers,
        data={"caption": "Unauthorized"},
        content_type="multipart/form-data",
    )
    deleted = client.delete(f"/api/posts/{post['id']}", headers=user_headers)

    assert (created.status_code, updated.status_code, deleted.status_code) == (403, 403, 403)
    assert "Unauthorized" not in str(client.get("/api/posts", headers=user_headers).get_json())


def test_another_merchant_cannot_edit_or_delete_post(client, mock_media):
    register(client, "MERCHANT", "owner@example.com", "Owner")
    register(client, "MERCHANT", "other@example.com", "Other")
    post = create_post(client, token_for(client, "owner@example.com"))
    other_headers = headers(token_for(client, "other@example.com"))

    updated = client.put(
        f"/api/posts/{post['id']}",
        headers=other_headers,
        data={"caption": "Alteração indevida"},
        content_type="multipart/form-data",
    )
    deleted = client.delete(f"/api/posts/{post['id']}", headers=other_headers)

    assert updated.status_code == 403
    assert deleted.status_code == 403


def test_post_owner_can_update_and_delete(client, mock_media):
    register(client, "MERCHANT", "owner@example.com", "Owner")
    owner_headers = headers(token_for(client, "owner@example.com"))
    post = create_post(client, token_for(client, "owner@example.com"))

    updated = client.put(
        f"/api/posts/{post['id']}",
        headers=owner_headers,
        data={"caption": "Legenda atualizada"},
        content_type="multipart/form-data",
    )
    deleted = client.delete(f"/api/posts/{post['id']}", headers=owner_headers)
    missing = client.get(f"/api/posts/{post['id']}", headers=owner_headers)

    assert updated.status_code == 200
    assert updated.get_json()["post"]["caption"] == "Legenda atualizada"
    assert deleted.status_code == 200
    assert missing.status_code == 404


def test_feed_like_toggle_comment_and_socket_events(client, app, mock_media):
    register(client, "MERCHANT", "owner@example.com", "Owner")
    register(client, "USER", "member@example.com", "Member")
    post = create_post(client, token_for(client, "owner@example.com"))
    user_token = token_for(client, "member@example.com")
    user_headers = headers(user_token)
    socket_client = socketio.test_client(app, auth={"token": user_token})
    assert socket_client.is_connected()

    first_like = client.post(f"/api/posts/{post['id']}/like", headers=user_headers)
    assert first_like.status_code == 200
    assert first_like.get_json() == {
        "post_id": post["id"],
        "likes_count": 1,
        "liked_by_me": True,
    }
    like_event = socket_client.get_received()
    assert like_event[0]["name"] == "post:like_updated"
    assert like_event[0]["args"][0] == {"post_id": post["id"], "likes_count": 1}

    duplicate_like = client.post(f"/api/posts/{post['id']}/like", headers=user_headers)
    assert duplicate_like.get_json()["likes_count"] == 0
    assert socket_client.get_received()[0]["name"] == "post:like_updated"
    with app.app_context():
        assert PostLike.query.filter_by(post_id=post["id"]).count() == 0

    comment = client.post(
        f"/api/posts/{post['id']}/comments",
        headers=user_headers,
        json={"content": "Muito bom!"},
    )
    assert comment.status_code == 201
    assert comment.get_json()["comment"]["author"]["name"] == "Member"
    received = socket_client.get_received()
    assert received[0]["name"] == "post:comment_created"
    assert received[0]["args"][0]["content"] == "Muito bom!"

    comments = client.get(f"/api/posts/{post['id']}/comments", headers=user_headers)
    assert comments.status_code == 200
    assert comments.get_json()["comments"][0]["content"] == "Muito bom!"

    feed = client.get("/api/posts?page=1&limit=10", headers=user_headers)
    assert feed.status_code == 200
    payload = feed.get_json()["posts"][0]
    assert payload["comments_count"] == 1
    assert payload["liked_by_me"] is False
    assert payload["establishment"]["name"] == "Owner Store"
    assert payload["comments"][0]["content"] == "Muito bom!"
    socket_client.disconnect()


def test_establishment_posts_and_case_insensitive_search(client, mock_media):
    register(client, "MERCHANT", "owner@example.com", "Owner")
    owner_token = token_for(client, "owner@example.com")
    post = create_post(client, owner_token)
    user = register(client, "USER", "member@example.com")
    user_headers = headers(token_for(client, "member@example.com"))

    store_posts = client.get(
        f"/api/establishments/{user['id']}/posts",
        headers=user_headers,
    )
    actual_store_posts = client.get(
        f"/api/establishments/{post['establishment']['id']}/posts",
        headers=user_headers,
    )
    detail = client.get(f"/api/posts/{post['id']}", headers=user_headers)
    search = client.get(
        "/api/establishments?q=COMIDA&category=restaurante",
        headers=user_headers,
    )

    assert store_posts.status_code == 404
    assert actual_store_posts.status_code == 200
    assert [item["id"] for item in actual_store_posts.get_json()["posts"]] == [post["id"]]
    assert detail.status_code == 200
    assert detail.get_json()["post"]["id"] == post["id"]
    assert search.status_code == 200
    assert [item["id"] for item in search.get_json()["establishments"]] == [post["establishment"]["id"]]


def test_media_service_checks_type_and_size():
    from app.services.media_service import (
        MediaTooLargeError,
        MediaValidationError,
        upload_image,
    )

    valid_image = FileStorage(
        stream=BytesIO(b"\x89PNG\r\n\x1a\nvalid"),
        filename="valid.png",
    )
    assert upload_image(valid_image, uploader=lambda *_args, **_kwargs: {"secure_url": "https://cdn.test/p.png"}) == "https://cdn.test/p.png"

    invalid_type = FileStorage(stream=BytesIO(b"not an image"), filename="bad.png")
    with pytest.raises(MediaValidationError, match="conteúdo"):
        upload_image(invalid_type, uploader=lambda *_args, **_kwargs: pytest.fail("upload should not happen"))

    oversized = FileStorage(
        stream=BytesIO(b"\x89PNG\r\n\x1a\n" + b"x" * (5 * 1024 * 1024)),
        filename="large.png",
    )
    with pytest.raises(MediaTooLargeError, match="5 MB"):
        upload_image(oversized, uploader=lambda *_args, **_kwargs: pytest.fail("upload should not happen"))


def test_oversized_post_image_returns_413(client):
    from app.services.media_service import MAX_IMAGE_SIZE

    register(client, "MERCHANT", "merchant@example.com", "Merchant")
    response = client.post(
        "/api/posts",
        headers=headers(token_for(client, "merchant@example.com")),
        data={
            "caption": "Imagem acima do limite",
            "image": (BytesIO(b"\x89PNG\r\n\x1a\n" + b"x" * MAX_IMAGE_SIZE), "large.png"),
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 413
    assert response.get_json() == {
        "message": "A requisição excede o tamanho permitido."
    }


def test_protected_feed_and_search_require_jwt(client):
    assert client.get("/api/posts").status_code == 401
    assert client.get("/api/establishments").status_code == 401
    assert client.get("/api/establishments/some-id/posts").status_code == 401
    assert client.get("/api/posts/some-id").status_code == 401


def test_comment_must_not_be_empty(client, mock_media):
    register(client, "MERCHANT", "owner@example.com", "Owner")
    post = create_post(client, token_for(client, "owner@example.com"))
    member = register(client, "USER")
    response = client.post(
        f"/api/posts/{post['id']}/comments",
        headers=headers(token_for(client, member["email"])),
        json={"content": "   "},
    )
    assert response.status_code == 400


def test_socket_handshake_requires_a_valid_jwt(app):
    assert not socketio.test_client(app).is_connected()
    assert not socketio.test_client(app, auth={"token": "invalid"}).is_connected()


def test_media_service_requires_configured_external_storage(monkeypatch):
    from app.services.media_service import MediaConfigurationError, upload_image

    monkeypatch.delenv("CLOUDINARY_URL", raising=False)
    image = FileStorage(
        stream=BytesIO(b"\x89PNG\r\n\x1a\nvalid"),
        filename="valid.png",
    )
    with pytest.raises(MediaConfigurationError, match="CLOUDINARY_URL"):
        upload_image(image)
