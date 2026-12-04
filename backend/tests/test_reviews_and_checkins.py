from io import BytesIO

import pytest

from app.extensions import db
from app.models.checkin_review import CheckinReview
from app.models.establishment import Establishment
from app.services.media_service import MAX_IMAGE_SIZE, MediaValidationError


def register(client, role, email, name):
    payload = {
        "name": name,
        "email": email,
        "password": "senha-segura",
        "role": role,
    }
    if role == "MERCHANT":
        payload.update({
            "establishment_name": f"Loja {name}",
            "category": "Restaurante",
            "address": "Rua Um, 10",
            "phone": "555-0101",
            "opening_hours": "Todos os dias",
            "description": "Comida local",
        })
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 201
    return response.get_json()["user"]


def token_for(client, email):
    response = client.post(
        "/api/auth/login",
        json={"email": email, "password": "senha-segura"},
    )
    assert response.status_code == 200
    return response.get_json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def photo_upload():
    return (BytesIO(b"image-bytes"), "establishment.png")


@pytest.fixture()
def mock_media(monkeypatch):
    monkeypatch.setattr(
        "app.services.checkin_review_service.upload_image",
        lambda _photo: "https://cdn.example.test/checkin.png",
    )


def create_review(client, establishment_id, email, rating, comment="Boa experiência"):
    return client.post(
        f"/api/establishments/{establishment_id}/reviews",
        headers=auth(token_for(client, email)),
        data={"rating": str(rating), "comment": comment, "photo": photo_upload()},
        content_type="multipart/form-data",
    )


def test_user_review_with_photo_recalculates_rounded_average(client, app, mock_media):
    merchant = register(client, "MERCHANT", "owner@example.com", "Proprietário")
    register(client, "USER", "one@example.com", "Pessoa Um")
    register(client, "USER", "two@example.com", "Pessoa Dois")
    establishment_id = merchant["establishment"]["id"]

    first = create_review(client, establishment_id, "one@example.com", 5)
    second = create_review(client, establishment_id, "two@example.com", 4)

    assert first.status_code == 201
    assert first.get_json()["entry"]["entry_type"] == "REVIEW"
    assert first.get_json()["entry"]["photo_url"] == "https://cdn.example.test/checkin.png"
    assert second.status_code == 201
    assert second.get_json()["establishment"] == {"avg_rating": 4.5, "reviews_count": 2}
    with app.app_context():
        establishment = db.session.get(Establishment, establishment_id)
        assert establishment.avg_rating == 4.5
        assert establishment.reviews_count == 2


def test_review_without_photo_returns_400_without_changing_summary(client, app):
    merchant = register(client, "MERCHANT", "owner@example.com", "Proprietário")
    register(client, "USER", "reviewer@example.com", "Avaliador")
    token = token_for(client, "reviewer@example.com")
    establishment_id = merchant["establishment"]["id"]

    response = client.post(
        f"/api/establishments/{establishment_id}/reviews",
        headers=auth(token),
        data={"rating": "5", "comment": "Ótimo atendimento"},
        content_type="multipart/form-data",
    )

    assert response.status_code == 400
    assert "foto no estabelecimento" in response.get_json()["message"].lower()
    with app.app_context():
        assert CheckinReview.query.count() == 0
        store = db.session.get(Establishment, establishment_id)
        assert store.avg_rating == 0
        assert store.reviews_count == 0


def test_oversized_review_photo_returns_413(client):
    merchant = register(client, "MERCHANT", "owner@example.com", "Proprietário")
    register(client, "USER", "reviewer@example.com", "Avaliador")
    response = client.post(
        f"/api/establishments/{merchant['establishment']['id']}/reviews",
        headers=auth(token_for(client, "reviewer@example.com")),
        data={
            "rating": "5",
            "comment": "Boa experiência",
            "photo": (
                BytesIO(b"\x89PNG\r\n\x1a\n" + b"x" * MAX_IMAGE_SIZE),
                "large.png",
            ),
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 413
    assert response.get_json() == {
        "message": "A requisição excede o tamanho permitido."
    }


def test_invalid_photo_returns_establishment_photo_validation_error(client, monkeypatch):
    merchant = register(client, "MERCHANT", "owner@example.com", "Proprietário")
    register(client, "USER", "reviewer@example.com", "Avaliador")
    def reject_photo(_photo):
        raise MediaValidationError("Formato inválido.")

    monkeypatch.setattr("app.services.checkin_review_service.upload_image", reject_photo)

    response = client.post(
        f"/api/establishments/{merchant['establishment']['id']}/reviews",
        headers=auth(token_for(client, "reviewer@example.com")),
        data={"rating": "5", "comment": "Boa experiência", "photo": photo_upload()},
        content_type="multipart/form-data",
    )

    assert response.status_code == 400
    assert "foto no estabelecimento" in response.get_json()["message"].lower()


@pytest.mark.parametrize(
    ("rating", "comment"),
    [
        ("0", "Nota inválida"),
        ("6", "Nota inválida"),
        ("4.5", "Nota não inteira"),
        ("5", "   "),
    ],
)
def test_review_rejects_invalid_rating_or_empty_comment(
    client,
    app,
    mock_media,
    rating,
    comment,
):
    merchant = register(client, "MERCHANT", "owner@example.com", "Proprietário")
    register(client, "USER", "reviewer@example.com", "Avaliador")
    response = client.post(
        f"/api/establishments/{merchant['establishment']['id']}/reviews",
        headers=auth(token_for(client, "reviewer@example.com")),
        data={"rating": rating, "comment": comment, "photo": photo_upload()},
        content_type="multipart/form-data",
    )

    assert response.status_code == 400
    with app.app_context():
        assert CheckinReview.query.count() == 0
        store = db.session.get(Establishment, merchant["establishment"]["id"])
        assert store.avg_rating == 0
        assert store.reviews_count == 0


def test_merchant_cannot_review_and_owner_cannot_check_in(client, mock_media):
    merchant = register(client, "MERCHANT", "owner@example.com", "Proprietário")
    merchant_token = token_for(client, "owner@example.com")
    establishment_id = merchant["establishment"]["id"]

    review = client.post(
        f"/api/establishments/{establishment_id}/reviews",
        headers=auth(merchant_token),
        data={"rating": "5", "comment": "Nota", "photo": photo_upload()},
        content_type="multipart/form-data",
    )
    checkin = client.post(
        f"/api/establishments/{establishment_id}/checkins",
        headers=auth(merchant_token),
        data={"comment": "Minha própria loja", "photo": photo_upload()},
        content_type="multipart/form-data",
    )

    assert review.status_code == 403
    assert checkin.status_code == 403


def test_checkin_without_stars_appears_in_gallery_not_main_feed(client, app, mock_media):
    merchant = register(client, "MERCHANT", "owner@example.com", "Proprietário")
    register(client, "USER", "visitor@example.com", "Visitante")
    register(client, "USER", "reviewer@example.com", "Avaliador")
    establishment_id = merchant["establishment"]["id"]
    visitor_token = token_for(client, "visitor@example.com")
    create_review(client, establishment_id, "reviewer@example.com", 5)

    created = client.post(
        f"/api/establishments/{establishment_id}/checkins",
        headers=auth(visitor_token),
        data={"comment": "Passei por aqui hoje", "photo": photo_upload()},
        content_type="multipart/form-data",
    )
    gallery = client.get(
        f"/api/establishments/{establishment_id}/checkins-reviews?type=checkin",
        headers=auth(visitor_token),
    )
    main_feed = client.get("/api/posts", headers=auth(visitor_token))

    assert created.status_code == 201
    assert created.get_json()["entry"]["entry_type"] == "CHECKIN"
    assert created.get_json()["entry"]["rating"] is None
    assert gallery.status_code == 200
    assert gallery.get_json()["entries"][0]["author"]["name"] == "Visitante"
    assert gallery.get_json()["establishment"] == {"avg_rating": 5.0, "reviews_count": 1}
    assert main_feed.status_code == 200
    assert main_feed.get_json()["posts"] == []
    with app.app_context():
        store = db.session.get(Establishment, establishment_id)
        assert store.avg_rating == 5
        assert store.reviews_count == 1


def test_user_checkin_with_optional_rating_contributes_to_average(client, mock_media):
    merchant = register(client, "MERCHANT", "owner@example.com", "Proprietário")
    register(client, "USER", "reviewer@example.com", "Visitante")
    establishment_id = merchant["establishment"]["id"]
    token = token_for(client, "reviewer@example.com")

    response = client.post(
        f"/api/establishments/{establishment_id}/checkins",
        headers=auth(token),
        data={"rating": "3", "comment": "Visita rápida", "photo": photo_upload()},
        content_type="multipart/form-data",
    )

    assert response.status_code == 201
    assert response.get_json()["establishment"] == {"avg_rating": 3.0, "reviews_count": 1}


def test_merchant_cannot_add_rating_to_another_establishments_checkin(client, mock_media):
    owner = register(client, "MERCHANT", "owner@example.com", "Proprietário")
    register(client, "MERCHANT", "visitor@example.com", "Outro Comerciante")
    token = token_for(client, "visitor@example.com")

    response = client.post(
        f"/api/establishments/{owner['establishment']['id']}/checkins",
        headers=auth(token),
        data={"rating": "4", "comment": "Visita", "photo": photo_upload()},
        content_type="multipart/form-data",
    )

    assert response.status_code == 400
    assert "somente usuários" in response.get_json()["message"].lower()
def test_only_entry_author_can_delete_and_deletion_recalculates_rating(client, mock_media):
    merchant = register(client, "MERCHANT", "owner@example.com", "Proprietário")
    register(client, "USER", "one@example.com", "Pessoa Um")
    register(client, "USER", "two@example.com", "Pessoa Dois")
    register(client, "USER", "other@example.com", "Outra Pessoa")
    establishment_id = merchant["establishment"]["id"]

    first = create_review(client, establishment_id, "one@example.com", 5).get_json()["entry"]
    second = create_review(client, establishment_id, "two@example.com", 4).get_json()["entry"]
    third_party = client.delete(
        f"/api/checkins-reviews/{first['id']}",
        headers=auth(token_for(client, "other@example.com")),
    )
    deleted = client.delete(
        f"/api/checkins-reviews/{first['id']}",
        headers=auth(token_for(client, "one@example.com")),
    )

    assert third_party.status_code == 403
    assert deleted.status_code == 200
    assert deleted.get_json()["establishment"] == {"avg_rating": 4.0, "reviews_count": 1}
    listing = client.get(
        f"/api/establishments/{establishment_id}/checkins-reviews?type=review",
        headers=auth(token_for(client, "two@example.com")),
    )
    assert listing.status_code == 200
    assert [entry["id"] for entry in listing.get_json()["entries"]] == [second["id"]]
