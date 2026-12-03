from flask_jwt_extended import decode_token
from flask_jwt_extended.exceptions import JWTExtendedException
from jwt.exceptions import PyJWTError

from app.extensions import socketio


def register_socket_handlers():
    @socketio.on("connect")
    def authenticate_socket(auth=None):
        token = auth.get("token") if isinstance(auth, dict) else None
        if not isinstance(token, str) or not token:
            raise ConnectionRefusedError("Autenticação obrigatória.")
        try:
            decode_token(token)
        except (JWTExtendedException, PyJWTError) as exc:
            raise ConnectionRefusedError("Token inválido ou expirado.") from exc

