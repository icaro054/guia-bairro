import uuid
from datetime import datetime, timezone

from sqlalchemy import CheckConstraint

from app.extensions import db


def utc_now():
    return datetime.now(timezone.utc)


class CheckinReview(db.Model):
    __tablename__ = "checkins_reviews"
    __table_args__ = (
        CheckConstraint(
            "entry_type IN ('REVIEW', 'CHECKIN')",
            name="ck_checkins_reviews_entry_type",
        ),
        CheckConstraint(
            "rating IS NULL OR (rating >= 1 AND rating <= 5)",
            name="ck_checkins_reviews_rating_range",
        ),
        CheckConstraint(
            "entry_type != 'REVIEW' OR rating IS NOT NULL",
            name="ck_checkins_reviews_review_rating",
        ),
        CheckConstraint(
            "length(trim(comment)) > 0",
            name="ck_checkins_reviews_comment_not_empty",
        ),
    )

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    establishment_id = db.Column(
        db.String(36),
        db.ForeignKey("establishments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = db.Column(
        db.String(36),
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    entry_type = db.Column(db.String(10), nullable=False)
    rating = db.Column(db.Integer)
    comment = db.Column(db.Text, nullable=False)
    photo_url = db.Column(db.String(1000), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now, index=True)

    establishment = db.relationship(
        "Establishment",
        backref=db.backref(
            "checkins_reviews",
            cascade="all, delete-orphan",
            passive_deletes=True,
        ),
    )
    user = db.relationship("User")
