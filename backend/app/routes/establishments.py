from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import db
from app.models.user import User
from app.services.establishment_service import (
    ForbiddenError,
    get_establishment,
    search_establishments,
    update_establishment_profile,
)
from app.services.post_service import PostNotFoundError, list_establishment_feed
from app.utils.rbac import role_required

establishments_bp = Blueprint(
    "establishments",
    __name__,
    url_prefix="/api/establishments",
)


@establishments_bp.get("")
@jwt_required()
def search():
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
        if page < 1 or limit < 1 or limit > 50:
            raise ValueError("page deve ser maior que zero e limit deve estar entre 1 e 50.")
        return jsonify(search_establishments(
            request.args.get("q", ""),
            request.args.get("category", ""),
            page,
            limit,
        )), 200
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400


@establishments_bp.get("/<establishment_id>/posts")
@jwt_required()
def establishment_posts(establishment_id):
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
        if page < 1 or limit < 1 or limit > 50:
            raise ValueError("page deve ser maior que zero e limit deve estar entre 1 e 50.")
        result = list_establishment_feed(establishment_id, get_jwt_identity(), page, limit)
        return jsonify(result), 200
    except PostNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400


@establishments_bp.get("/<establishment_id>")
@jwt_required()
def establishment_profile(establishment_id):
    establishment = get_establishment(establishment_id)
    if not establishment:
        return jsonify({"message": "Estabelecimento não encontrado."}), 404
    return jsonify({"establishment": establishment.to_dict()}), 200


@establishments_bp.put("/<establishment_id>")
@jwt_required()
@role_required("MERCHANT")
def edit_establishment(establishment_id):
    establishment = get_establishment(establishment_id)
    if not establishment:
        return jsonify({"message": "Estabelecimento não encontrado."}), 404

    user = db.session.get(User, get_jwt_identity())
    try:
        updated = update_establishment_profile(
            establishment,
            user,
            request.get_json(silent=True) or {},
        )
        return jsonify({"establishment": updated.to_dict()}), 200
    except ForbiddenError as exc:
        return jsonify({"message": str(exc)}), 403
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400
