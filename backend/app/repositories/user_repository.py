from app.extensions import db
from app.models.user import User


def get_user_by_id(user_id):
    return db.session.get(User, user_id)


def update_user(user, data):
    for field in ("name", "bio", "avatar_url"):
        if field in data:
            value = data[field]
            setattr(user, field, value.strip() if isinstance(value, str) and field == "name" else value)
    return user
