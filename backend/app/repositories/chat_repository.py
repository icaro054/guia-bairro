from datetime import datetime, timezone

from sqlalchemy import func, or_

from app.extensions import db
from app.models.conversation import Conversation
from app.models.establishment import Establishment
from app.models.message import Message
from app.models.user import User


def get_establishment(establishment_id):
    return db.session.get(Establishment, establishment_id)


def get_user(user_id):
    return db.session.get(User, user_id)


def get_conversation(conversation_id):
    return db.session.get(Conversation, conversation_id)


def get_conversation_for_pair(user_id, establishment_id):
    return Conversation.query.filter_by(
        user_id=user_id,
        establishment_id=establishment_id,
    ).first()


def create_conversation(user_id, establishment_id):
    conversation = Conversation(user_id=user_id, establishment_id=establishment_id)
    db.session.add(conversation)
    db.session.commit()
    return conversation


def list_conversations_for_user(user_id):
    return (
        Conversation.query.join(Establishment)
        .filter(or_(Conversation.user_id == user_id, Establishment.owner_id == user_id))
        .order_by(Conversation.updated_at.desc(), Conversation.id.desc())
        .all()
    )


def get_last_message(conversation_id):
    return (
        Message.query.filter_by(conversation_id=conversation_id)
        .order_by(Message.created_at.desc(), Message.id.desc())
        .first()
    )


def count_unread_messages(conversation_id, current_user_id):
    return (
        db.session.query(func.count(Message.id))
        .filter(
            Message.conversation_id == conversation_id,
            Message.sender_id != current_user_id,
            Message.is_read.is_(False),
        )
        .scalar()
    )


def list_messages(conversation_id, page, limit):
    query = Message.query.filter_by(conversation_id=conversation_id)
    total = query.count()
    messages = (
        query.order_by(Message.created_at.desc(), Message.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    messages.reverse()
    return messages, total


def create_message(conversation, sender, content):
    message = Message(
        conversation=conversation,
        sender=sender,
        content=content,
        is_read=False,
    )
    conversation.updated_at = datetime.now(timezone.utc)
    db.session.add(message)
    db.session.commit()
    return message


def mark_messages_read(conversation_id, current_user_id):
    updated = (
        Message.query.filter(
            Message.conversation_id == conversation_id,
            Message.sender_id != current_user_id,
            Message.is_read.is_(False),
        )
        .update({Message.is_read: True}, synchronize_session=False)
    )
    db.session.commit()
    return updated
