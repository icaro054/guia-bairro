from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required

from app.services.checkin_review_service import (
    CheckinReviewForbiddenError,
    CheckinReviewNotFoundError,
    CheckinReviewValidationError,
    MediaConfigurationError,
    MediaUploadError,
    create_checkin,
    create_review,
    delete_own_entry,
    list_establishment_entries,
)
from app.utils.rbac import role_required

checkin_reviews_bp = Blueprint("checkin_reviews", __name__, url_prefix="/api")


def _pagination(default_limit=12):
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", default_limit))
    except (TypeError, ValueError) as exc:
        raise ValueError("page e limit devem ser números inteiros.") from exc
    if page < 1 or limit < 1 or limit > 50:
        raise ValueError("page deve ser maior que zero e limit deve estar entre 1 e 50.")
    return page, limit


@checkin_reviews_bp.post("/establishments/<establishment_id>/reviews")
@jwt_required()
@role_required("USER")
def review(establishment_id):
    try:
        result = create_review(
            establishment_id,
            get_jwt_identity(),
            request.form.get("rating"),
            request.form.get("comment"),
            request.files.get("photo"),
        )
        return jsonify(result), 201
    except CheckinReviewNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404
    except CheckinReviewValidationError as exc:
        return jsonify({"message": str(exc)}), 400
    except MediaConfigurationError as exc:
        return jsonify({"message": str(exc)}), 503
    except MediaUploadError as exc:
        return jsonify({"message": str(exc)}), 502


@checkin_reviews_bp.post("/establishments/<establishment_id>/checkins")
@jwt_required()
def checkin(establishment_id):
    try:
        result = create_checkin(
            establishment_id,
            get_jwt_identity(),
            get_jwt().get("role"),
            request.form.get("rating"),
            request.form.get("comment"),
            request.files.get("photo"),
        )
        return jsonify(result), 201
    except CheckinReviewNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404
    except CheckinReviewForbiddenError as exc:
        return jsonify({"message": str(exc)}), 403
    except CheckinReviewValidationError as exc:
        return jsonify({"message": str(exc)}), 400
    except MediaConfigurationError as exc:
        return jsonify({"message": str(exc)}), 503
    except MediaUploadError as exc:
        return jsonify({"message": str(exc)}), 502


@checkin_reviews_bp.get("/establishments/<establishment_id>/checkins-reviews")
@jwt_required()
def entries(establishment_id):
    try:
        page, limit = _pagination()
        result = list_establishment_entries(
            establishment_id,
            request.args.get("type", "all"),
            page,
            limit,
        )
        return jsonify(result), 200
    except CheckinReviewNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404
    except CheckinReviewValidationError as exc:
        return jsonify({"message": str(exc)}), 400
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400


@checkin_reviews_bp.delete("/checkins-reviews/<entry_id>")
@jwt_required()
def remove_entry(entry_id):
    try:
        summary = delete_own_entry(entry_id, get_jwt_identity())
        return jsonify({"message": "Registro excluído.", "establishment": summary}), 200
    except CheckinReviewNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404
    except CheckinReviewForbiddenError as exc:
        return jsonify({"message": str(exc)}), 403
