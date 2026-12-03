from app.extensions import db
from app.models.establishment import Establishment
from sqlalchemy import or_


def get_establishment_by_id(establishment_id):
    return db.session.get(Establishment, establishment_id)


def search_establishments(query_text=None, category=None, page=1, limit=10):
    query = Establishment.query
    if query_text:
        pattern = f"%{query_text.strip()}%"
        query = query.filter(
            or_(
                Establishment.name.ilike(pattern),
                Establishment.description.ilike(pattern),
            )
        )
    if category:
        query = query.filter(Establishment.category.ilike(f"%{category.strip()}%"))
    total = query.count()
    items = (
        query.order_by(Establishment.name.asc(), Establishment.id.asc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    return items, total


def update_establishment(establishment, data):
    allowed = (
        "name",
        "category",
        "description",
        "address",
        "phone",
        "opening_hours",
        "cover_url",
    )
    for field in allowed:
        if field in data:
            value = data[field]
            setattr(
                establishment,
                field,
                value.strip() if isinstance(value, str) and field != "description" else value,
            )
    return establishment
