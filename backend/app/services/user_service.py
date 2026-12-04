from app.extensions import db
from app.repositories.user_repository import get_user_by_id, update_user


def get_public_profile(user_id):
    return get_user_by_id(user_id)


def update_profile(user, data):
    if not isinstance(data, dict):
        raise ValueError("Dados inválidos.")
    if "name" in data and (not isinstance(data["name"], str) or not data["name"].strip()):
        raise ValueError("O nome não pode estar vazio.")
    if "avatar_url" in data and data["avatar_url"] is not None:
        if not isinstance(data["avatar_url"], str):
            raise ValueError("avatar_url inválido.")

    updated = update_user(user, data)
    db.session.commit()
    return updated
