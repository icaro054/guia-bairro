from datetime import datetime, timedelta, timezone

from app.extensions import db, socketio
from app.models.message import Message


PASSWORD = "senha-segura"


def register(client, email, name, role="USER"):
    payload = {
        "name": name,
        "email": email,
        "password": PASSWORD,
        "role": role,
    }
    if role == "MERCHANT":
        payload["establishment"] = {
            "name": f"Loja de {name}",
            "category": "Comércio",
            "address": "Rua do Bairro, 10",
            "phone": "555-0100",
            "opening_hours": "Todos os dias",
        }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 201, response.get_json()
    return response.get_json()["user"]


def login(client, email):
    response = client.post(
        "/api/auth/login",
        json={"email": email, "password": PASSWORD},
    )
    assert response.status_code == 200
    return {
        "Authorization": f"Bearer {response.get_json()['access_token']}",
    }, response.get_json()["access_token"]


def create_chat(client, headers, establishment_id):
    return client.post(
        "/api/chats",
        headers=headers,
        json={"establishment_id": establishment_id},
    )


def test_create_conversation_is_idempotent(client):
    customer = register(client, "customer@example.com", "Cliente")
    owner = register(client, "owner@example.com", "Dono", "MERCHANT")
    customer_headers, _ = login(client, customer["email"])

    first = create_chat(client, customer_headers, owner["establishment_id"])
    second = create_chat(client, customer_headers, owner["establishment_id"])

    assert first.status_code == 201
    assert second.status_code == 200
    assert first.get_json()["conversation"]["id"] == second.get_json()["conversation"]["id"]


def test_owner_cannot_start_conversation_with_own_establishment(client):
    owner = register(client, "owner@example.com", "Dono", "MERCHANT")
    owner_headers, _ = login(client, owner["email"])

    response = create_chat(client, owner_headers, owner["establishment_id"])

    assert response.status_code == 403


def test_messages_persist_and_read_state_updates_unread_count(client):
    customer = register(client, "customer@example.com", "Cliente")
    owner = register(client, "owner@example.com", "Dono", "MERCHANT")
    customer_headers, _ = login(client, customer["email"])
    owner_headers, _ = login(client, owner["email"])
    conversation = create_chat(client, customer_headers, owner["establishment_id"]).get_json()["conversation"]

    sent = client.post(
        f"/api/chats/{conversation['id']}/messages",
        headers=customer_headers,
        json={"content": "Olá, a loja está aberta?"},
    )
    owner_chats = client.get("/api/chats", headers=owner_headers)
    customer_chats = client.get("/api/chats", headers=customer_headers)
    history = client.get(
        f"/api/chats/{conversation['id']}/messages?page=1&limit=30",
        headers=owner_headers,
    )
    marked_read = client.patch(f"/api/chats/{conversation['id']}/read", headers=owner_headers)
    owner_chats_after_read = client.get("/api/chats", headers=owner_headers)

    assert sent.status_code == 201
    assert sent.get_json()["message"]["content"] == "Olá, a loja está aberta?"
    assert history.status_code == 200
    assert [message["id"] for message in history.get_json()["messages"]] == [
        sent.get_json()["message"]["id"],
    ]
    assert owner_chats.get_json()["conversations"][0]["unread_count"] == 1
    assert owner_chats.get_json()["conversations"][0]["other_party"]["name"] == "Cliente"
    assert customer_chats.get_json()["conversations"][0]["other_party"]["name"] == "Loja de Dono"
    assert customer_chats.get_json()["conversations"][0]["last_message"]["content"] == "Olá, a loja está aberta?"
    assert marked_read.status_code == 200
    assert owner_chats_after_read.get_json()["conversations"][0]["unread_count"] == 0


def test_history_paginates_latest_messages_in_chronological_order(client, app):
    customer = register(client, "customer@example.com", "Cliente")
    owner = register(client, "owner@example.com", "Dono", "MERCHANT")
    customer_headers, _ = login(client, customer["email"])
    conversation = create_chat(client, customer_headers, owner["establishment_id"]).get_json()["conversation"]

    with app.app_context():
        base_time = datetime(2026, 1, 1, tzinfo=timezone.utc)
        db.session.add_all([
            Message(
                conversation_id=conversation["id"],
                sender_id=customer["id"],
                content=f"Mensagem {index:02}",
                created_at=base_time + timedelta(seconds=index),
            )
            for index in range(31)
        ])
        db.session.commit()

    latest = client.get(
        f"/api/chats/{conversation['id']}/messages?page=1&limit=30",
        headers=customer_headers,
    )
    earlier = client.get(
        f"/api/chats/{conversation['id']}/messages?page=2&limit=30",
        headers=customer_headers,
    )

    assert [message["content"] for message in latest.get_json()["messages"]] == [
        f"Mensagem {index:02}" for index in range(1, 31)
    ]
    assert latest.get_json()["has_more"] is True
    assert [message["content"] for message in earlier.get_json()["messages"]] == ["Mensagem 00"]
    assert earlier.get_json()["has_more"] is False


def test_empty_or_whitespace_message_is_rejected(client):
    customer = register(client, "customer@example.com", "Cliente")
    owner = register(client, "owner@example.com", "Dono", "MERCHANT")
    customer_headers, _ = login(client, customer["email"])
    conversation = create_chat(client, customer_headers, owner["establishment_id"]).get_json()["conversation"]

    for content in ("", "   \n\t  "):
        response = client.post(
            f"/api/chats/{conversation['id']}/messages",
            headers=customer_headers,
            json={"content": content},
        )
        assert response.status_code == 400


def test_non_participant_cannot_read_send_or_mark_read(client):
    customer = register(client, "customer@example.com", "Cliente")
    owner = register(client, "owner@example.com", "Dono", "MERCHANT")
    third_party = register(client, "third@example.com", "Terceiro")
    customer_headers, _ = login(client, customer["email"])
    third_headers, _ = login(client, third_party["email"])
    conversation = create_chat(client, customer_headers, owner["establishment_id"]).get_json()["conversation"]

    history = client.get(f"/api/chats/{conversation['id']}/messages", headers=third_headers)
    sent = client.post(
        f"/api/chats/{conversation['id']}/messages",
        headers=third_headers,
        json={"content": "Mensagem indevida"},
    )
    marked_read = client.patch(f"/api/chats/{conversation['id']}/read", headers=third_headers)

    assert (history.status_code, sent.status_code, marked_read.status_code) == (403, 403, 403)


def test_socket_chat_room_and_messages_are_restricted_to_participants(client, app):
    customer = register(client, "customer@example.com", "Cliente")
    owner = register(client, "owner@example.com", "Dono", "MERCHANT")
    third_party = register(client, "third@example.com", "Terceiro")
    customer_headers, customer_token = login(client, customer["email"])
    owner_headers, _ = login(client, owner["email"])
    _, third_token = login(client, third_party["email"])
    conversation = create_chat(client, customer_headers, owner["establishment_id"]).get_json()["conversation"]

    participant_socket = socketio.test_client(app, auth={"token": customer_token})
    third_socket = socketio.test_client(app, auth={"token": third_token})
    joined = participant_socket.emit(
        "chat:join",
        {"conversation_id": conversation["id"]},
        callback=True,
    )
    denied_join = third_socket.emit(
        "chat:join",
        {"conversation_id": conversation["id"]},
        callback=True,
    )
    denied_send = third_socket.emit(
        "chat:send_message",
        {"conversation_id": conversation["id"], "content": "Mensagem indevida"},
        callback=True,
    )

    sent = client.post(
        f"/api/chats/{conversation['id']}/messages",
        headers=owner_headers,
        json={"content": "Recebi sua mensagem."},
    )
    received = participant_socket.get_received()

    assert joined["ok"] is True
    assert denied_join["ok"] is False
    assert denied_send["ok"] is False
    socket_sent = participant_socket.emit(
        "chat:send_message",
        {"conversation_id": conversation["id"], "content": "Mensagem enviada pelo socket."},
        callback=True,
    )
    assert sent.status_code == 201
    assert socket_sent["ok"] is True
    live_messages = [event for event in received if event["name"] == "chat:new_message"]
    live_messages.extend(
        event for event in participant_socket.get_received()
        if event["name"] == "chat:new_message"
    )
    assert len(live_messages) == 2
    assert sent.get_json()["message"]["id"] in [event["args"][0]["id"] for event in live_messages]
    assert socket_sent["message"]["content"] == "Mensagem enviada pelo socket."
    assert {event["args"][0]["sender_name"] for event in live_messages} == {"Dono", "Cliente"}

    participant_socket.disconnect()
    third_socket.disconnect()
