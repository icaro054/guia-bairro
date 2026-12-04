from sqlalchemy.exc import IntegrityError

from app.extensions import db, socketio
from app.repositories import chat_repository


class ChatNotFoundError(LookupError):
    pass


class ChatForbiddenError(PermissionError):
    pass


class ChatValidationError(ValueError):
    pass


def _serialize_message(message):
    return {
        "id": message.id,
        "conversation_id": message.conversation_id,
        "sender_id": message.sender_id,
        "sender_name": message.sender.name,
        "content": message.content,
        "is_read": message.is_read,
        "created_at": message.created_at.isoformat() if message.created_at else None,
    }


def _serialize_conversation(conversation, current_user_id):
    establishment = conversation.establishment
    if current_user_id == conversation.user_id:
        other_party = {
            "id": establishment.id,
            "name": establishment.name,
            "avatar_url": None,
            "cover_url": establishment.cover_url,
            "establishment_id": establishment.id,
        }
    else:
        customer = conversation.user
        other_party = {
            "id": customer.id,
            "name": customer.name,
            "avatar_url": customer.avatar_url,
            "cover_url": None,
            "establishment_id": establishment.id,
        }

    last_message = chat_repository.get_last_message(conversation.id)
    return {
        "id": conversation.id,
        "user_id": conversation.user_id,
        "establishment_id": conversation.establishment_id,
        "created_at": conversation.created_at.isoformat() if conversation.created_at else None,
        "updated_at": conversation.updated_at.isoformat() if conversation.updated_at else None,
        "other_party": other_party,
        "last_message": _serialize_message(last_message) if last_message else None,
        "unread_count": chat_repository.count_unread_messages(conversation.id, current_user_id),
    }


def start_conversation(current_user_id, establishment_id):
    user = chat_repository.get_user(current_user_id)
    if not user:
        raise ChatNotFoundError("Usuário não encontrado.")
    if not isinstance(establishment_id, str) or not establishment_id.strip():
        raise ChatValidationError("establishment_id é obrigatório.")

    establishment = chat_repository.get_establishment(establishment_id.strip())
    if not establishment:
        raise ChatNotFoundError("Estabelecimento não encontrado.")
    if establishment.owner_id == current_user_id:
        raise ChatForbiddenError("O dono não pode iniciar uma conversa com o próprio estabelecimento.")
    if user.role != "USER":
        raise ChatForbiddenError("Somente usuários comuns podem iniciar uma conversa.")

    conversation = chat_repository.get_conversation_for_pair(user.id, establishment.id)
    if conversation:
        return conversation, False

    try:
        return chat_repository.create_conversation(user.id, establishment.id), True
    except IntegrityError:
        db.session.rollback()
        conversation = chat_repository.get_conversation_for_pair(user.id, establishment.id)
        if conversation:
            return conversation, False
        raise


def _get_participant_conversation(conversation_id, current_user_id):
    conversation = chat_repository.get_conversation(conversation_id)
    if not conversation:
        raise ChatNotFoundError("Conversa não encontrada.")
    if (
        conversation.user_id != current_user_id
        and conversation.establishment.owner_id != current_user_id
    ):
        raise ChatForbiddenError("Você não participa desta conversa.")
    return conversation


def authorize_conversation(conversation_id, current_user_id):
    return _get_participant_conversation(conversation_id, current_user_id)


def list_conversations(current_user_id):
    conversations = chat_repository.list_conversations_for_user(current_user_id)
    return {
        "conversations": [
            _serialize_conversation(conversation, current_user_id)
            for conversation in conversations
        ]
    }


def list_messages(conversation_id, current_user_id, page, limit):
    _get_participant_conversation(conversation_id, current_user_id)
    if page < 1 or limit < 1 or limit > 50:
        raise ChatValidationError("page deve ser maior que zero e limit deve estar entre 1 e 50.")
    messages, total = chat_repository.list_messages(conversation_id, page, limit)
    return {
        "messages": [_serialize_message(message) for message in messages],
        "page": page,
        "limit": limit,
        "total": total,
        "has_more": page * limit < total,
    }


def create_message(conversation_id, sender_id, content):
    conversation = _get_participant_conversation(conversation_id, sender_id)
    if not isinstance(content, str) or not content.strip():
        raise ChatValidationError("A mensagem não pode estar vazia.")
    sender = chat_repository.get_user(sender_id)
    if not sender:
        raise ChatNotFoundError("Usuário não encontrado.")

    message = chat_repository.create_message(conversation, sender, content.strip())
    payload = _serialize_message(message)
    socketio.emit("chat:new_message", payload, to=f"chat_{conversation.id}")
    return payload


def mark_as_read(conversation_id, current_user_id):
    _get_participant_conversation(conversation_id, current_user_id)
    return chat_repository.mark_messages_read(conversation_id, current_user_id)
