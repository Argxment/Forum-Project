from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Comment, Like, Post, User
from app.schemas.social import CommentView, Page, PostView
from app.services.media import remove_files


def require_post(db: Session, post_id: int) -> Post:
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(404, "Post not found")
    return post


def require_owner(entry: Post | Comment, user: User):
    if entry.author_id != user.id:
        raise HTTPException(403, "Only the author may change this entry")


def post_query(viewer: User | None):
    likes = select(func.count()).select_from(Like).where(Like.post_id == Post.id)
    comments = (
        select(func.count()).select_from(Comment).where(Comment.post_id == Post.id)
    )
    liked = (
        select(Like.id)
        .where(Like.post_id == Post.id, Like.user_id == (viewer.id if viewer else None))
        .exists()
    )
    return select(
        Post.id,
        Post.content,
        Post.media,
        Post.created_at,
        Post.updated_at,
        User,
        likes.scalar_subquery().label("likes_count"),
        comments.scalar_subquery().label("comments_count"),
        liked.label("is_liked"),
    ).join(User, Post.author_id == User.id)


def feed(
    db: Session, viewer: User | None, page: Page, author_id: int | None = None
) -> list[PostView]:
    query = post_query(viewer)
    if author_id is not None:
        query = query.where(Post.author_id == author_id)
    query = (
        query.order_by(Post.created_at.desc(), Post.id.desc())
        .limit(page.limit)
        .offset(page.offset)
    )
    return [PostView(author=row.User, **row._mapping) for row in db.execute(query)]


def read_post(db: Session, post_id: int, viewer: User | None) -> PostView:
    row = db.execute(post_query(viewer).where(Post.id == post_id)).one_or_none()
    if row is None:
        raise HTTPException(404, "Post not found")
    return PostView(author=row.User, **row._mapping)


def save_post(
    db: Session,
    user: User,
    content: str,
    post_id: int | None = None,
    *,
    media: list[str] | None = None,
) -> PostView:
    if post_id is None:
        post = Post(author_id=user.id, content=content, media=media)
        db.add(post)
    else:
        post = require_post(db, post_id)
        require_owner(post, user)
        post.content = content
    db.flush()
    result = read_post(db, post.id, user)
    db.commit()
    return result


def remove_entry(db: Session, user: User, entry: Post | Comment):
    require_owner(entry, user)
    attachments = entry.media if isinstance(entry, Post) else None
    db.delete(entry)
    db.commit()
    if attachments:
        remove_files(attachments)


def comments(db: Session, post_id: int, page: Page):
    require_post(db, post_id)
    query = (
        select(Comment, User)
        .join(User, Comment.author_id == User.id)
        .where(Comment.post_id == post_id)
        .order_by(Comment.created_at, Comment.id)
    )
    return [
        comment_view(entry, author)
        for entry, author in db.execute(query.limit(page.limit).offset(page.offset))
    ]


def comment_view(entry: Comment, user: User) -> CommentView:
    return CommentView(
        id=entry.id,
        post_id=entry.post_id,
        content=entry.content,
        created_at=entry.created_at,
        updated_at=entry.updated_at,
        author=user,
    )


def add_comment(db: Session, post_id: int, user: User, content: str):
    require_post(db, post_id)
    entry = Comment(post_id=post_id, author_id=user.id, content=content)
    db.add(entry)
    db.commit()
    return comment_view(entry, user)


def delete_comment(db: Session, comment_id: int, user: User):
    entry = db.get(Comment, comment_id)
    if entry is None:
        raise HTTPException(404, "Comment not found")
    remove_entry(db, user, entry)
