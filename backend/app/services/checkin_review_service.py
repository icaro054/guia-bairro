from app.repositories import checkin_review_repository
from app.services.media_service import (
    MediaConfigurationError,
    MediaUploadError,
    MediaValidationError,
    upload_image,
)


class CheckinReviewNotFoundError(LookupError):
    pass


class CheckinReviewForbiddenError(PermissionError):
    pass


class CheckinReviewValidationError(ValueError):
    pass


def _parse_rating(value, required):
    if value is None or (isinstance(value, str) and not value.strip()):
        if required:
            raise CheckinReviewValidationError("A avaliação deve incluir uma nota de 1 a 5.")
        return None
    if isinstance(value, bool):
        raise CheckinReviewValidationError("A nota deve ser um número inteiro de 1 a 5.")
    normalized = str(value).strip()
    if not normalized.isascii() or not normalized.isdecimal():
        raise CheckinReviewValidationError("A nota deve ser um número inteiro de 1 a 5.")
    rating = int(normalized)
    if rating < 1 or rating > 5:
        raise CheckinReviewValidationError("A nota deve estar entre 1 e 5.")
    return rating


def _validate_comment(comment):
    if not isinstance(comment, str) or not comment.strip():
        raise CheckinReviewValidationError("O comentário/relato não pode estar vazio.")
    return comment.strip()


def _photo_url(photo):
    if not photo or not photo.filename:
        raise CheckinReviewValidationError("A foto no estabelecimento é obrigatória.")
    try:
        return upload_image(photo)
    except MediaValidationError as exc:
        raise CheckinReviewValidationError(
            f"A foto no estabelecimento é obrigatória e deve ser válida. {exc}"
        ) from exc


def _entry_dict(entry):
    return {
        "id": entry.id,
        "establishment_id": entry.establishment_id,
        "entry_type": entry.entry_type,
        "rating": entry.rating,
        "comment": entry.comment,
        "photo_url": entry.photo_url,
        "created_at": entry.created_at.isoformat() if entry.created_at else None,
        "author": {
            "id": entry.user.id,
            "name": entry.user.name,
            "avatar_url": entry.user.avatar_url,
        },
    }


def _summary(establishment):
    return {
        "avg_rating": establishment.avg_rating,
        "reviews_count": establishment.reviews_count,
    }


def create_review(establishment_id, user_id, rating_value, comment, photo):
    if not checkin_review_repository.get_establishment(establishment_id):
        raise CheckinReviewNotFoundError("Estabelecimento não encontrado.")
    rating = _parse_rating(rating_value, required=True)
    clean_comment = _validate_comment(comment)
    photo_url = _photo_url(photo)
    result = checkin_review_repository.create_entry(
        establishment_id,
        user_id,
        "REVIEW",
        rating,
        clean_comment,
        photo_url,
    )
    if not result:
        raise CheckinReviewNotFoundError("Estabelecimento não encontrado.")
    entry, establishment = result
    return {"entry": _entry_dict(entry), "establishment": _summary(establishment)}


def create_checkin(establishment_id, user_id, role, rating_value, comment, photo):
    establishment = checkin_review_repository.get_establishment(establishment_id)
    if not establishment:
        raise CheckinReviewNotFoundError("Estabelecimento não encontrado.")
    if establishment.owner_id == user_id:
        raise CheckinReviewForbiddenError("O proprietário não pode fazer check-in na própria loja.")

    has_rating = rating_value is not None and (
        not isinstance(rating_value, str) or bool(rating_value.strip())
    )
    if has_rating and role != "USER":
        raise CheckinReviewValidationError("Somente usuários podem atribuir estrelas ao check-in.")
    rating = _parse_rating(rating_value, required=False)
    clean_comment = _validate_comment(comment)
    photo_url = _photo_url(photo)
    result = checkin_review_repository.create_entry(
        establishment_id,
        user_id,
        "CHECKIN",
        rating,
        clean_comment,
        photo_url,
    )
    if not result:
        raise CheckinReviewNotFoundError("Estabelecimento não encontrado.")
    entry, establishment = result
    return {"entry": _entry_dict(entry), "establishment": _summary(establishment)}


def list_establishment_entries(establishment_id, entry_type, page, limit):
    establishment = checkin_review_repository.get_establishment(establishment_id)
    if not establishment:
        raise CheckinReviewNotFoundError("Estabelecimento não encontrado.")

    normalized_type = None
    if entry_type and entry_type.lower() != "all":
        normalized_type = entry_type.upper()
        if normalized_type not in ("REVIEW", "CHECKIN"):
            raise CheckinReviewValidationError("type deve ser all, review ou checkin.")

    entries, total = checkin_review_repository.list_entries(
        establishment_id,
        normalized_type,
        page,
        limit,
    )
    return {
        "entries": [_entry_dict(entry) for entry in entries],
        "page": page,
        "limit": limit,
        "total": total,
        "has_more": page * limit < total,
        "establishment": _summary(establishment),
    }


def delete_own_entry(entry_id, user_id):
    entry = checkin_review_repository.get_entry(entry_id)
    if not entry:
        raise CheckinReviewNotFoundError("Registro não encontrado.")
    if entry.user_id != user_id:
        raise CheckinReviewForbiddenError("Somente o autor pode excluir este registro.")
    establishment = checkin_review_repository.delete_entry(entry_id)
    if not establishment:
        raise CheckinReviewNotFoundError("Registro não encontrado.")
    return _summary(establishment)


__all__ = [
    "CheckinReviewForbiddenError",
    "CheckinReviewNotFoundError",
    "CheckinReviewValidationError",
    "MediaConfigurationError",
    "MediaUploadError",
    "create_checkin",
    "create_review",
    "delete_own_entry",
    "list_establishment_entries",
]
