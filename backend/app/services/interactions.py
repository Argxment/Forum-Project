from fastapi import HTTPException
from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from app.models import Follow, Like
from app.services.posts import require_post
from app.services.users import require_user


def set_relation(
    db: Session, model: type[Follow] | type[Like], enabled: bool, **keys: int
):
    if enabled:
        insert = sqlite_insert if db.get_bind().dialect.name == "sqlite" else pg_insert
        statement = (
            insert(model)
            .values(**keys)
            .on_conflict_do_nothing(index_elements=list(keys))
        )
    else:
        statement = delete(model).filter_by(**keys)
    db.execute(statement)
    db.commit()


def like(db: Session, post_id: int, user_id: int, *, enabled: bool):
    require_post(db, post_id)
    set_relation(db, Like, enabled, post_id=post_id, user_id=user_id)


def follow(db: Session, target: int, user_id: int, *, enabled: bool):
    if target == user_id:
        raise HTTPException(400, "Cannot follow yourself")
    require_user(db, target)
    set_relation(db, Follow, enabled, follower_id=user_id, following_id=target)
