import uuid
from datetime import datetime, timezone

from sqlalchemy import UniqueConstraint

from app.extensions import db


def utc_now():
    return datetime.now(timezone.utc)


class Conversation(db.Model):
    __tablename__ = "conversations"
    __table_args__ = (
        UniqueConstraint("user_id", "establishment_id", name="uq_conversations_user_establishment"),
    )

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(
        db.String(36),
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    establishment_id = db.Column(
        db.String(36),
        db.ForeignKey("establishments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now, index=True)

    user = db.relationship(
        "User",
        backref=db.backref("conversations", cascade="all, delete-orphan", passive_deletes=True),
    )
    establishment = db.relationship(
        "Establishment",
        backref=db.backref("conversations", cascade="all, delete-orphan", passive_deletes=True),
    )
    messages = db.relationship(
        "Message",
        back_populates="conversation",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
