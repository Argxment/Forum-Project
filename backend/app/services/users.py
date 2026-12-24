from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Follow, User
from app.schemas.social import Page, Profile, ProfileUpdate


def require_user(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(404, "User not found")
    return user


def profile(db: Session, user: User, viewer: User | None) -> Profile:
    followers = (
        select(func.count()).select_from(Follow).where(Follow.following_id == user.id)
    )
    following = (
        select(func.count()).select_from(Follow).where(Follow.follower_id == user.id)
    )
    subscribed = followers.where(Follow.follower_id == (viewer.id if viewer else None))
    counts = db.execute(
        select(
            followers.scalar_subquery(),
            following.scalar_subquery(),
            subscribed.scalar_subquery(),
        )
    ).one()
    return Profile(
        id=user.id,
        username=user.username,
        display_name=user.display_name,
        avatar_url=user.avatar_url,
        bio=user.bio,
        followers_count=counts[0],
        following_count=counts[1],
        is_following=bool(counts[2]),
    )


def edit_profile(db: Session, user: User, data: ProfileUpdate) -> Profile:
    for field, value in data.model_dump(exclude_unset=True, mode="json").items():
        setattr(user, field, value)
    db.commit()
    return profile(db, user, user)


def search(db: Session, q: str, page: Page):
    term = q.strip()
    if not term:
        raise HTTPException(422, "Empty search")
    query = select(User).where(
        User.username.icontains(term, autoescape=True)
        | User.display_name.icontains(term, autoescape=True)
    )
    return db.scalars(
        query.order_by(User.username).limit(page.limit).offset(page.offset)
    ).all()


def connections(db: Session, user_id: int, page: Page, *, followers: bool):
    require_user(db, user_id)
    target, source = Follow.following_id, Follow.follower_id
    if followers:
        target, source = source, target
    query = (
        select(User)
        .join(Follow, User.id == target)
        .where(source == user_id)
        .order_by(User.id)
    )
    return db.scalars(query.limit(page.limit).offset(page.offset)).all()
