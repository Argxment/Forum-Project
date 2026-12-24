from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import CurrentUser, Viewer
from app.db.session import DbSession
from app.schemas.social import (
    Page,
    PostView,
    Profile,
    ProfileUpdate,
    PublicUser,
    ResourceId,
)
from app.services import interactions, posts, users

router = APIRouter(prefix="/users", tags=["Users"])
Pagination = Annotated[Page, Depends()]


@router.get("/search", response_model=list[PublicUser])
def search_users(
    db: DbSession,
    page: Pagination,
    q: Annotated[str, Query(min_length=1, max_length=80)],
):
    return users.search(db, q, page)


@router.patch("/me")
def update_profile(db: DbSession, user: CurrentUser, data: ProfileUpdate) -> Profile:
    return users.edit_profile(db, user, data)


@router.get("/{user_id}", openapi_extra={"security": [{}, {"HTTPBearer": []}]})
def get_profile(db: DbSession, user_id: ResourceId, viewer: Viewer) -> Profile:
    return users.profile(db, users.require_user(db, user_id), viewer)


@router.get("/{user_id}/posts", openapi_extra={"security": [{}]})
def list_user_posts(
    db: DbSession, user_id: ResourceId, viewer: Viewer, page: Pagination
) -> list[PostView]:
    users.require_user(db, user_id)
    return posts.feed(db, viewer, page, user_id)


@router.get("/{user_id}/followers", response_model=list[PublicUser])
def followers(db: DbSession, user_id: ResourceId, page: Pagination):
    return users.connections(db, user_id, page, followers=True)


@router.get("/{user_id}/following", response_model=list[PublicUser])
def following(db: DbSession, user_id: ResourceId, page: Pagination):
    return users.connections(db, user_id, page, followers=False)


@router.post("/{user_id}/follow", status_code=204)
def follow(db: DbSession, user_id: ResourceId, user: CurrentUser):
    interactions.follow(db, user_id, user.id, enabled=True)


@router.delete("/{user_id}/follow", status_code=204)
def unfollow(db: DbSession, user_id: ResourceId, user: CurrentUser):
    interactions.follow(db, user_id, user.id, enabled=False)
