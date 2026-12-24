from datetime import UTC, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

ResourceId = Annotated[int, Field(gt=0, le=2**63 - 1)]


class Page(BaseModel):
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0, le=2**63 - 1)


class PublicUser(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    display_name: str
    avatar_url: str | None


class Profile(PublicUser):
    bio: str | None
    followers_count: int
    following_count: int
    is_following: bool


class ProfileUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    display_name: str | None = Field(default=None, min_length=1, max_length=80)
    bio: str | None = Field(default=None, max_length=500)
    avatar_url: HttpUrl | None = None

    @field_validator("display_name")
    @classmethod
    def require_name(cls, value):
        if value is None:
            raise ValueError("Display name cannot be null")
        return value


class Content(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    content: str = Field(min_length=1, max_length=10000)


class Entry(BaseModel):
    id: int
    content: str
    author: PublicUser
    created_at: datetime
    updated_at: datetime

    @field_validator("created_at", "updated_at")
    @classmethod
    def utc(cls, value: datetime) -> datetime:
        # SQLite returns naive UTC timestamps.
        return value.astimezone(UTC) if value.tzinfo else value.replace(tzinfo=UTC)


class PostView(Entry):
    media: list[str] | None = None
    likes_count: int
    comments_count: int
    is_liked: bool


class CommentView(Entry):
    post_id: int
