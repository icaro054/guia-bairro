from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.services.chat_service import (
    ChatForbiddenError,
    ChatNotFoundError,
    ChatValidationError,
    create_message,
    list_conversations,
    list_messages,
    mark_as_read,
    start_conversation,
)

chats_bp = Blueprint("chats", __name__, url_prefix="/api/chats")


def _pagination():
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 30))
    except (TypeError, ValueError) as exc:
        raise ChatValidationError("page e limit devem ser números inteiros.") from exc
    return page, limit


@chats_bp.post("")
@jwt_required()
def create():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}
    try:
        conversation, created = start_conversation(
            get_jwt_identity(),
            data.get("establishment_id"),
        )
        return jsonify({
            "conversation": {
                "id": conversation.id,
                "user_id": conversation.user_id,
                "establishment_id": conversation.establishment_id,
                "created_at": conversation.created_at.isoformat() if conversation.created_at else None,
                "updated_at": conversation.updated_at.isoformat() if conversation.updated_at else None,
            }
        }), 201 if created else 200
    except ChatForbiddenError as exc:
        return jsonify({"message": str(exc)}), 403
    except ChatNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404
    except ChatValidationError as exc:
        return jsonify({"message": str(exc)}), 400


@chats_bp.get("")
@jwt_required()
def index():
    return jsonify(list_conversations(get_jwt_identity())), 200


@chats_bp.get("/<conversation_id>/messages")
@jwt_required()
def messages(conversation_id):
    try:
        page, limit = _pagination()
        return jsonify(list_messages(conversation_id, get_jwt_identity(), page, limit)), 200
    except ChatForbiddenError as exc:
        return jsonify({"message": str(exc)}), 403
    except ChatNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404
    except ChatValidationError as exc:
        return jsonify({"message": str(exc)}), 400


@chats_bp.post("/<conversation_id>/messages")
@jwt_required()
def send_message(conversation_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}
    try:
        message = create_message(conversation_id, get_jwt_identity(), data.get("content"))
        return jsonify({"message": message}), 201
    except ChatForbiddenError as exc:
        return jsonify({"message": str(exc)}), 403
    except ChatNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404
    except ChatValidationError as exc:
        return jsonify({"message": str(exc)}), 400


@chats_bp.patch("/<conversation_id>/read")
@jwt_required()
def mark_read(conversation_id):
    try:
        updated_count = mark_as_read(conversation_id, get_jwt_identity())
        return jsonify({"updated_count": updated_count}), 200
    except ChatForbiddenError as exc:
        return jsonify({"message": str(exc)}), 403
    except ChatNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404
