from typing import Annotated

from fastapi import APIRouter, Depends, Form, UploadFile
from fastapi.responses import FileResponse

from app.core.dependencies import CurrentUser, Viewer
from app.db.session import DbSession
from app.schemas.social import CommentView, Content, Page, PostView, ResourceId
from app.services import interactions, media, posts

router = APIRouter(tags=["Posts"])
Pagination = Annotated[Page, Depends()]


@router.get("/posts", openapi_extra={"security": [{}]})
def feed(db: DbSession, viewer: Viewer, page: Pagination) -> list[PostView]:
    return posts.feed(db, viewer, page)


@router.get("/posts/{post_id}", openapi_extra={"security": [{}]})
def get_post(db: DbSession, post_id: ResourceId, viewer: Viewer) -> PostView:
    return posts.read_post(db, post_id, viewer)


@router.post("/posts", status_code=201)
def create_post(db: DbSession, user: CurrentUser, data: Content) -> PostView:
    return posts.save_post(db, user, data.content)


@router.patch("/posts/{post_id}")
def edit_post(
    db: DbSession, user: CurrentUser, post_id: ResourceId, data: Content
) -> PostView:
    return posts.save_post(db, user, data.content, post_id)


@router.delete("/posts/{post_id}", status_code=204)
def delete_post(db: DbSession, user: CurrentUser, post_id: ResourceId):
    posts.remove_entry(db, user, posts.require_post(db, post_id))


@router.get("/posts/{post_id}/comments")
def list_comments(
    db: DbSession, post_id: ResourceId, page: Pagination
) -> list[CommentView]:
    return posts.comments(db, post_id, page)


@router.post("/posts/{post_id}/comments", status_code=201)
def add_comment(
    db: DbSession, user: CurrentUser, post_id: ResourceId, data: Content
) -> CommentView:
    return posts.add_comment(db, post_id, user, data.content)


@router.delete("/comments/{comment_id}", status_code=204)
def delete_comment(db: DbSession, user: CurrentUser, comment_id: ResourceId):
    posts.delete_comment(db, comment_id, user)


@router.post("/posts/{post_id}/like", status_code=204)
def like(db: DbSession, user: CurrentUser, post_id: ResourceId):
    interactions.like(db, post_id, user.id, enabled=True)


@router.delete("/posts/{post_id}/like", status_code=204)
def unlike(db: DbSession, user: CurrentUser, post_id: ResourceId):
    interactions.like(db, post_id, user.id, enabled=False)


@router.post(
    "/posts/with-media",
    status_code=201,
    responses={
        413: {"description": "Attachment limit exceeded"},
        415: {"description": "Unsupported format"},
    },
)
def publish_media(
    db: DbSession,
    user: CurrentUser,
    content: Annotated[str, Form(min_length=1, max_length=10000, pattern=r"\S")],
    files: list[UploadFile],
) -> PostView:
    keys = []
    try:
        media.store(files, keys)
        return posts.save_post(db, user, content.strip(), media=keys)
    except Exception:
        media.remove_files(keys)
        raise


@router.get("/media/{key}", response_class=FileResponse)
def attachment(key: str):
    return media.serve(key)
