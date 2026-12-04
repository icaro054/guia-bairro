from flask import request, session
from flask_socketio import emit, join_room, leave_room

from app.extensions import socketio
from app.services.chat_service import (
    ChatForbiddenError,
    ChatNotFoundError,
    ChatValidationError,
    authorize_conversation,
    create_message,
)


def _error_payload(exc):
    code = "forbidden" if isinstance(exc, ChatForbiddenError) else "invalid_request"
    if isinstance(exc, ChatNotFoundError):
        code = "not_found"
    return {"code": code, "message": str(exc)}


def register_chat_handlers():
    @socketio.on("chat:join")
    def join_chat(data):
        data = data if isinstance(data, dict) else {}
        conversation_id = data.get("conversation_id")
        try:
            if not isinstance(conversation_id, str) or not conversation_id:
                raise ChatValidationError("conversation_id é obrigatório.")
            authorize_conversation(conversation_id, session.get("user_id"))
            room = f"chat_{conversation_id}"
            join_room(room)
            confirmation = {"conversation_id": conversation_id, "room": room}
            emit("chat:joined", confirmation, to=request.sid)
            return {"ok": True, **confirmation}
        except (ChatForbiddenError, ChatNotFoundError, ChatValidationError) as exc:
            emit("chat:error", _error_payload(exc), to=request.sid)
            return {"ok": False, "error": _error_payload(exc)}

    @socketio.on("chat:leave")
    def leave_chat(data):
        data = data if isinstance(data, dict) else {}
        conversation_id = data.get("conversation_id")
        if isinstance(conversation_id, str) and conversation_id:
            leave_room(f"chat_{conversation_id}")
            return {"ok": True, "conversation_id": conversation_id}
        return {"ok": False, "error": {"code": "invalid_request", "message": "conversation_id é obrigatório."}}

    @socketio.on("chat:send_message")
    def send_chat_message(data):
        data = data if isinstance(data, dict) else {}
        try:
            message = create_message(
                data.get("conversation_id"),
                session.get("user_id"),
                data.get("content"),
            )
            return {"ok": True, "message": message}
        except (ChatForbiddenError, ChatNotFoundError, ChatValidationError) as exc:
            error = _error_payload(exc)
            emit("chat:error", error, to=request.sid)
            return {"ok": False, "error": error}
