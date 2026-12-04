from sqlalchemy import func, select

from app.extensions import db
from app.models.establishment import Establishment
from app.models.post import Post, PostComment, PostLike


def get_post(post_id):
    return db.session.get(Post, post_id)


def get_establishment_by_owner(owner_id):
    return Establishment.query.filter_by(owner_id=owner_id).first()


def list_posts(page, limit, establishment_id=None):
    query = Post.query
    if establishment_id:
        query = query.filter_by(establishment_id=establishment_id)
    total = query.count()
    posts = (
        query.order_by(Post.created_at.desc(), Post.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    return posts, total


def list_establishment_posts(establishment_id, page, limit):
    return list_posts(page, limit, establishment_id)


def create_post(establishment_id, image_url, caption):
    post = Post(establishment_id=establishment_id, image_url=image_url, caption=caption)
    db.session.add(post)
    db.session.commit()
    return post


def update_post(post, changes):
    if "image_url" in changes:
        post.image_url = changes["image_url"]
    if "caption" in changes:
        post.caption = changes["caption"]
    db.session.commit()
    return post


def delete_post(post):
    db.session.delete(post)
    db.session.commit()


def toggle_post_like(post_id, user_id):
    post = db.session.execute(
        select(Post).where(Post.id == post_id).with_for_update()
    ).scalar_one_or_none()
    if not post:
        return None, False

    like = PostLike.query.filter_by(post_id=post_id, user_id=user_id).first()
    liked = like is None
    if liked:
        db.session.add(PostLike(post_id=post_id, user_id=user_id))
    else:
        db.session.delete(like)
    db.session.flush()
    post.likes_count = db.session.query(func.count(PostLike.id)).filter_by(post_id=post_id).scalar()
    db.session.commit()
    return post, liked


def create_comment(post_id, user_id, content):
    comment = PostComment(post_id=post_id, user_id=user_id, content=content)
    db.session.add(comment)
    db.session.commit()
    return comment


def list_comments(post_id, page, limit):
    query = PostComment.query.filter_by(post_id=post_id)
    total = query.count()
    comments = (
        query.order_by(PostComment.created_at.desc(), PostComment.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    return comments, total


def get_post_comment_count(post_id):
    return db.session.query(func.count(PostComment.id)).filter_by(post_id=post_id).scalar()


def get_post_like_state(post_id, user_id):
    return PostLike.query.filter_by(post_id=post_id, user_id=user_id).first() is not None
