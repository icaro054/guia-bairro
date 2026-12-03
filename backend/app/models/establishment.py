import uuid
from datetime import datetime, timezone

from app.extensions import db


class Establishment(db.Model):
    __tablename__ = "establishments"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    owner_id = db.Column(db.String(36), db.ForeignKey("users.id"), unique=True, nullable=False)
    name = db.Column(db.String(160), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    address = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(50), nullable=False)
    opening_hours = db.Column(db.String(255), nullable=False)
    cover_url = db.Column(db.String(500))
    avg_rating = db.Column(db.Float, nullable=False, default=0.0)
    reviews_count = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    owner = db.relationship("User", back_populates="establishment")

    def to_dict(self):
        return {
            "id": self.id,
            "owner_id": self.owner_id,
            "name": self.name,
            "category": self.category,
            "description": self.description,
            "address": self.address,
            "phone": self.phone,
            "opening_hours": self.opening_hours,
            "cover_url": self.cover_url,
            "avg_rating": self.avg_rating,
            "reviews_count": self.reviews_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
