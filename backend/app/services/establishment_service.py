from app.extensions import db
from app.repositories.establishment_repository import (
    get_establishment_by_id,
    search_establishments as search_establishment_records,
    update_establishment,
)


class ForbiddenError(PermissionError):
    pass


def get_establishment(establishment_id):
    return get_establishment_by_id(establishment_id)


def search_establishments(query_text, category, page, limit):
    establishments, total = search_establishment_records(
        query_text=query_text,
        category=category,
        page=page,
        limit=limit,
    )
    return {
        "establishments": [establishment.to_dict() for establishment in establishments],
        "page": page,
        "limit": limit,
        "total": total,
        "has_more": page * limit < total,
    }


def update_establishment_profile(establishment, user, data):
    if not isinstance(data, dict):
        raise ValueError("Dados inválidos.")
    if user.role != "MERCHANT" or establishment.owner_id != user.id:
        raise ForbiddenError("Somente o comerciante proprietário pode editar este estabelecimento.")

    for field in ("name", "category", "address", "phone", "opening_hours"):
        if field in data and (not isinstance(data[field], str) or not data[field].strip()):
            raise ValueError(f"{field} não pode estar vazio.")

    updated = update_establishment(establishment, data)
    db.session.commit()
    return updated
