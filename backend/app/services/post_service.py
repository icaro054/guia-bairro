from app.extensions import socketio
from app.repositories import post_repository
from app.repositories.establishment_repository import get_establishment_by_id
from app.repositories.user_repository import get_user_by_id
from app.services.media_service import upload_image


class PostNotFoundError(LookupError):
    pass


class PostForbiddenError(PermissionError):
    pass


class PostValidationError(ValueError):
    pass


def _comment_dict(comment):
    author = comment.user
    return {
        "id": comment.id,
        "post_id": comment.post_id,
        "content": comment.content,
        "created_at": comment.created_at.isoformat() if comment.created_at else None,
        "author": {
            "id": author.id,
            "name": author.name,
            "avatar_url": author.avatar_url,
        },
    }


def _post_dict(post, current_user_id, comments=None, comments_count=None):
    establishment = post.establishment
    recent_comments = comments
    if recent_comments is None:
        recent_comments, _ = post_repository.list_comments(post.id, 1, 3)
        recent_comments.reverse()

    if comments_count is None:
        comments_count = post_repository.get_post_comment_count(post.id)

    return {
        "id": post.id,
        "image_url": post.image_url,
        "caption": post.caption,
        "likes_count": post.likes_count,
        "comments_count": comments_count,
        "liked_by_me": post_repository.get_post_like_state(post.id, current_user_id),
        "created_at": post.created_at.isoformat() if post.created_at else None,
        "updated_at": post.updated_at.isoformat() if post.updated_at else None,
        "establishment": {
            "id": establishment.id,
            "name": establishment.name,
            "category": establishment.category,
            "cover_url": establishment.cover_url,
        },
        "comments": [_comment_dict(comment) for comment in recent_comments],
    }


def serialize_post(post, current_user_id):
    return _post_dict(post, current_user_id)


def get_post(post_id, current_user_id):
    post = post_repository.get_post(post_id)
    if not post:
        raise PostNotFoundError("Postagem não encontrada.")
    return serialize_post(post, current_user_id)


def list_feed(current_user_id, page, limit, establishment_id=None):
    posts, total = post_repository.list_posts(page, limit, establishment_id)
    return {
        "posts": [serialize_post(post, current_user_id) for post in posts],
        "page": page,
        "limit": limit,
        "total": total,
        "has_more": page * limit < total,
    }


def list_establishment_feed(establishment_id, current_user_id, page, limit):
    if not get_establishment_by_id(establishment_id):
        raise PostNotFoundError("Estabelecimento não encontrado.")
    posts, total = post_repository.list_establishment_posts(establishment_id, page, limit)
    return {
        "posts": [serialize_post(post, current_user_id) for post in posts],
        "page": page,
        "limit": limit,
        "total": total,
        "has_more": page * limit < total,
    }


def _owned_post(post_id, user_id):
    post = post_repository.get_post(post_id)
    if not post:
        raise PostNotFoundError("Postagem não encontrada.")
    if post.establishment.owner_id != user_id:
        raise PostForbiddenError("Somente o comerciante proprietário pode alterar esta postagem.")
    return post


def create_post(user_id, image_file, caption):
    establishment = post_repository.get_establishment_by_owner(user_id)
    if not establishment:
        raise PostValidationError("O comerciante não possui um estabelecimento.")
    if not image_file:
        raise PostValidationError("A imagem é obrigatória.")
    image_url = upload_image(image_file)
    return post_repository.create_post(establishment.id, image_url, (caption or "").strip())


def update_post(post_id, user_id, image_file=None, caption=None):
    post = _owned_post(post_id, user_id)
    changes = {}
    if image_file:
        changes["image_url"] = upload_image(image_file)
    if caption is not None:
        changes["caption"] = caption.strip()
    if not changes:
        raise PostValidationError("Informe uma legenda ou imagem para atualizar.")
    return post_repository.update_post(post, changes)


def delete_post(post_id, user_id):
    post = _owned_post(post_id, user_id)
    post_repository.delete_post(post)


def toggle_like(post_id, user_id):
    post, liked = post_repository.toggle_post_like(post_id, user_id)
    if not post:
        raise PostNotFoundError("Postagem não encontrada.")
    event = {"post_id": post.id, "likes_count": post.likes_count}
    socketio.emit("post:like_updated", event)
    return {**event, "liked_by_me": liked}


def add_comment(post_id, user_id, content):
    post = post_repository.get_post(post_id)
    if not post:
        raise PostNotFoundError("Postagem não encontrada.")
    if not isinstance(content, str) or not content.strip():
        raise PostValidationError("O comentário não pode estar vazio.")
    author = get_user_by_id(user_id)
    if not author:
        raise PostValidationError("Usuário não encontrado.")
    comment = post_repository.create_comment(post_id, user_id, content.strip())
    serialized = _comment_dict(comment)
    socketio.emit("post:comment_created", serialized)
    return serialized


def get_comments(post_id, page, limit):
    if not post_repository.get_post(post_id):
        raise PostNotFoundError("Postagem não encontrada.")
    comments, total = post_repository.list_comments(post_id, page, limit)
    comments.reverse()
    return {
        "comments": [_comment_dict(comment) for comment in comments],
        "page": page,
        "limit": limit,
        "total": total,
        "has_more": page * limit < total,
    }


def post_details(post, current_user_id):
    return _post_dict(post, current_user_id)
