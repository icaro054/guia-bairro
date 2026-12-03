from sqlalchemy import func, select

from app.extensions import db
from app.models.checkin_review import CheckinReview
from app.models.establishment import Establishment


def get_establishment(establishment_id):
    return db.session.get(Establishment, establishment_id)


def get_entry(entry_id):
    return db.session.get(CheckinReview, entry_id)


def create_entry(establishment_id, user_id, entry_type, rating, comment, photo_url):
    establishment = db.session.execute(
        select(Establishment)
        .where(Establishment.id == establishment_id)
        .with_for_update()
    ).scalar_one_or_none()
    if not establishment:
        return None

    entry = CheckinReview(
        establishment_id=establishment_id,
        user_id=user_id,
        entry_type=entry_type,
        rating=rating,
        comment=comment,
        photo_url=photo_url,
    )
    db.session.add(entry)
    db.session.flush()
    _recalculate_rating(establishment)
    db.session.commit()
    return entry, establishment


def list_entries(establishment_id, entry_type, page, limit):
    query = CheckinReview.query.filter_by(establishment_id=establishment_id)
    if entry_type:
        query = query.filter_by(entry_type=entry_type)
    total = query.count()
    entries = (
        query.order_by(CheckinReview.created_at.desc(), CheckinReview.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    return entries, total


def delete_entry(entry_id):
    entry = db.session.execute(
        select(CheckinReview).where(CheckinReview.id == entry_id).with_for_update()
    ).scalar_one_or_none()
    if not entry:
        return None

    establishment = db.session.execute(
        select(Establishment)
        .where(Establishment.id == entry.establishment_id)
        .with_for_update()
    ).scalar_one()
    db.session.delete(entry)
    db.session.flush()
    _recalculate_rating(establishment)
    db.session.commit()
    return establishment


def _recalculate_rating(establishment):
    average, count = (
        db.session.query(
            func.avg(CheckinReview.rating),
            func.count(CheckinReview.id),
        )
        .filter(
            CheckinReview.establishment_id == establishment.id,
            CheckinReview.rating.is_not(None),
        )
        .one()
    )
    establishment.avg_rating = round(float(average), 1) if average is not None else 0.0
    establishment.reviews_count = count
