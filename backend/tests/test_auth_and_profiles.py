import pytest

from app.models.establishment import Establishment
from app.models.user import User


def register_user(client, role="USER", email="morador@example.com", name="Morador"):
    payload = {
        "name": name,
        "email": email,
        "password": "senha-segura",
        "role": role,
    }
    if role == "MERCHANT":
        payload.update({
            "establishment_name": "Loja Central",
            "category": "Restaurante",
            "address": "Rua das Flores, 10",
            "phone": "555-0100",
            "opening_hours": "Seg-Dom 09:00-22:00",
            "description": "Comida local",
        })
    return client.post("/api/auth/register", json=payload)


def auth_header(client, email="morador@example.com", password="senha-segura"):
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    token = response.get_json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.parametrize("role", ["USER", "MERCHANT"])
def test_register_and_login_role(client, app, role):
    email = f"{role.lower()}@example.com"
    response = register_user(client, role=role, email=email, name=f"{role} Teste")
    assert response.status_code == 201

    login = client.post("/api/auth/login", json={"email": email, "password": "senha-segura"})
    assert login.status_code == 200
    body = login.get_json()
    assert body["access_token"]
    assert body["user"]["role"] == role

    if role == "MERCHANT":
        assert body["user"]["establishment_id"]
        with app.app_context():
            user = User.query.filter_by(email=email).first()
            establishment = Establishment.query.filter_by(owner_id=user.id).first()
            assert establishment is not None
            assert establishment.owner_id == user.id


def test_duplicate_email_and_wrong_password(client):
    register_user(client)
    duplicate = register_user(client)
    assert duplicate.status_code == 409

    wrong = client.post(
        "/api/auth/login",
        json={"email": "morador@example.com", "password": "senha-incorreta"},
    )
    assert wrong.status_code == 401


@pytest.mark.parametrize(
    "method,path",
    [
        ("get", "/api/auth/me"),
        ("put", "/api/users/me"),
        ("get", "/api/users/some-id"),
        ("get", "/api/establishments/some-id"),
        ("put", "/api/establishments/some-id"),
    ],
)
def test_protected_routes_require_token(client, method, path):
    response = getattr(client, method)(path, json={})
    assert response.status_code == 401


def test_edit_own_profile(client):
    register_user(client)
    headers = auth_header(client)

    response = client.put(
        "/api/users/me",
        headers=headers,
        json={"name": "Morador Atualizado", "bio": "Minha descrição", "avatar_url": "https://example.com/avatar.png"},
    )
    assert response.status_code == 200
    assert response.get_json()["user"]["name"] == "Morador Atualizado"
    assert response.get_json()["user"]["bio"] == "Minha descrição"


def test_user_cannot_edit_establishment(client, app):
    register_user(client)
    merchant = register_user(
        client,
        role="MERCHANT",
        email="comerciante@example.com",
        name="Comerciante",
    )
    assert merchant.status_code == 201

    with app.app_context():
        establishment = Establishment.query.first()
        establishment_id = establishment.id

    headers = auth_header(client)
    response = client.put(
        f"/api/establishments/{establishment_id}",
        headers=headers,
        json={"name": "Loja Alterada"},
    )
    assert response.status_code == 403


def test_other_merchant_cannot_edit_establishment(client, app):
    register_user(
        client,
        role="MERCHANT",
        email="donol@example.com",
        name="Dono 1",
    )
    register_user(
        client,
        role="MERCHANT",
        email="outro@example.com",
        name="Dono 2",
    )

    with app.app_context():
        establishments = Establishment.query.order_by(Establishment.created_at).all()
        first_id = establishments[0].id

    headers = auth_header(client, email="outro@example.com")
    response = client.put(
        f"/api/establishments/{first_id}",
        headers=headers,
        json={"name": "Loja Inválida"},
    )
    assert response.status_code == 403
