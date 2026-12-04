from flask import session
from flask_jwt_extended import decode_token
from flask_jwt_extended.exceptions import JWTExtendedException
from jwt.exceptions import PyJWTError
from flask import session

from app.extensions import socketio


def register_socket_handlers():
    @socketio.on("connect")
    def authenticate_socket(auth=None):
        token = auth.get("token") if isinstance(auth, dict) else None
        if not isinstance(token, str) or not token:
            raise ConnectionRefusedError("Autenticação obrigatória.")
        try:
            token_data = decode_token(token)
        except (JWTExtendedException, PyJWTError) as exc:
            raise ConnectionRefusedError("Token inválido ou expirado.") from exc
        user_id = token_data.get("sub")
        if not user_id:
            raise ConnectionRefusedError("Token sem identidade válida.")
        session["user_id"] = user_id

    from app.sockets.chat_events import register_chat_handlers

    register_chat_handlers()

