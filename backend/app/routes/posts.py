from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.services.media_service import (
    MediaConfigurationError,
    MediaUploadError,
    MediaValidationError,
)
from app.services.post_service import (
    PostForbiddenError,
    PostNotFoundError,
    PostValidationError,
    add_comment,
    create_post,
    delete_post,
    get_post,
    get_comments,
    list_feed,
    post_details,
    update_post,
    toggle_like,
)
from app.utils.rbac import role_required

posts_bp = Blueprint("posts", __name__, url_prefix="/api/posts")


def _pagination():
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
    except (TypeError, ValueError):
        raise ValueError("page e limit devem ser números inteiros.")
    if page < 1 or limit < 1 or limit > 50:
        raise ValueError("page deve ser maior que zero e limit deve estar entre 1 e 50.")
    return page, limit


@posts_bp.get("")
@jwt_required()
def feed():
    try:
        page, limit = _pagination()
        result = list_feed(
            get_jwt_identity(),
            page,
            limit,
            request.args.get("establishment_id"),
        )
        return jsonify(result), 200
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400


@posts_bp.get("/<post_id>")
@jwt_required()
def detail(post_id):
    try:
        return jsonify({"post": get_post(post_id, get_jwt_identity())}), 200
    except PostNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404


@posts_bp.post("")
@jwt_required()
@role_required("MERCHANT")
def create():
    try:
        post = create_post(
            get_jwt_identity(),
            request.files.get("image"),
            request.form.get("caption", ""),
        )
        return jsonify({"post": post_details(post, get_jwt_identity())}), 201
    except (PostValidationError, MediaValidationError) as exc:
        return jsonify({"message": str(exc)}), 400
    except MediaConfigurationError as exc:
        return jsonify({"message": str(exc)}), 503
    except MediaUploadError as exc:
        return jsonify({"message": str(exc)}), 502


@posts_bp.put("/<post_id>")
@jwt_required()
@role_required("MERCHANT")
def edit(post_id):
    try:
        post = update_post(
            post_id,
            get_jwt_identity(),
            request.files.get("image"),
            request.form.get("caption") if "caption" in request.form else None,
        )
        return jsonify({"post": post_details(post, get_jwt_identity())}), 200
    except PostNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404
    except PostForbiddenError as exc:
        return jsonify({"message": str(exc)}), 403
    except (PostValidationError, MediaValidationError) as exc:
        return jsonify({"message": str(exc)}), 400
    except MediaConfigurationError as exc:
        return jsonify({"message": str(exc)}), 503
    except MediaUploadError as exc:
        return jsonify({"message": str(exc)}), 502


@posts_bp.delete("/<post_id>")
@jwt_required()
@role_required("MERCHANT")
def remove(post_id):
    try:
        delete_post(post_id, get_jwt_identity())
        return jsonify({"message": "Postagem excluída."}), 200
    except PostNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404
    except PostForbiddenError as exc:
        return jsonify({"message": str(exc)}), 403


@posts_bp.post("/<post_id>/like")
@jwt_required()
def like(post_id):
    try:
        return jsonify(toggle_like(post_id, get_jwt_identity())), 200
    except PostNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404


@posts_bp.get("/<post_id>/comments")
@jwt_required()
def comments(post_id):
    try:
        page, limit = _pagination()
        return jsonify(get_comments(post_id, page, limit)), 200
    except PostNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400


@posts_bp.post("/<post_id>/comments")
@jwt_required()
def comment(post_id):
    try:
        data = request.get_json(silent=True) or {}
        return jsonify({"comment": add_comment(post_id, get_jwt_identity(), data.get("content"))}), 201
    except PostNotFoundError as exc:
        return jsonify({"message": str(exc)}), 404
    except PostValidationError as exc:
        return jsonify({"message": str(exc)}), 400
