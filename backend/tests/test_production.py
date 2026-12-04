from flask import request
from flask_jwt_extended import create_access_token

from app import create_app
from app.extensions import socketio


class MultiOriginConfig:
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = "test-secret-key-with-more-than-32-characters"
    JWT_SECRET_KEY = "test-jwt-secret-key-with-more-than-32-characters"
    FRONTEND_URL = "https://bairro.example/, https://preview.example"


def test_health_endpoint_returns_json(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_rest_cors_allows_configured_frontend_origins():
    app = create_app(MultiOriginConfig)
    client = app.test_client()
    with app.app_context():
        token = create_access_token(identity="test-user")

    for origin in ("https://bairro.example", "https://preview.example"):
        response = client.get("/api/health", headers={"Origin": origin})
        assert response.headers["Access-Control-Allow-Origin"] == origin
        socket_client = socketio.test_client(
            app,
            auth={"token": token},
            headers={"Origin": origin},
        )
        assert socket_client.is_connected()
        socket_client.disconnect()

    disallowed = client.get(
        "/api/health",
        headers={"Origin": "https://unlisted.example"},
    )
    assert "Access-Control-Allow-Origin" not in disallowed.headers
    assert (
        app.extensions["socketio"].server.eio.cors_allowed_origins
        == ["https://bairro.example", "https://preview.example"]
    )


def test_unhandled_http_errors_use_json(client):
    not_found = client.get("/api/not-a-route")
    method_not_allowed = client.post("/api/health")

    assert not_found.status_code == 404
    assert not_found.get_json() == {"message": "Rota não encontrada."}
    assert method_not_allowed.status_code == 405
    assert method_not_allowed.get_json() == {"message": "Método não permitido."}


def test_oversized_request_returns_json_413(app):
    app.config["MAX_CONTENT_LENGTH"] = 32

    @app.post("/api/test-large-request")
    def read_request_body():
        request.get_data()
        return {"status": "ok"}

    response = app.test_client().post(
        "/api/test-large-request",
        data=b"x" * 33,
        content_type="application/octet-stream",
    )

    assert response.status_code == 413
    assert response.get_json() == {
        "message": "A requisição excede o tamanho permitido."
    }


def test_unexpected_error_returns_generic_json_500(app):
    app.config["PROPAGATE_EXCEPTIONS"] = False

    @app.get("/api/test-server-error")
    def raise_server_error():
        raise RuntimeError("internal detail")

    response = app.test_client().get("/api/test-server-error")

    assert response.status_code == 500
    assert response.get_json() == {"message": "Erro interno do servidor."}
    assert "internal detail" not in response.get_data(as_text=True)
