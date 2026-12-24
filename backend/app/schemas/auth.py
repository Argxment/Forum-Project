from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr


class Register(BaseModel):
    username: str = Field(pattern=r"^[a-zA-Z0-9_]{3,30}$")
    email: EmailStr = Field(max_length=255)
    password: SecretStr = Field(min_length=8, max_length=128)
    display_name: str | None = Field(default=None, min_length=1, max_length=80)


class Login(BaseModel):
    login: str = Field(min_length=1, max_length=255, description="Email or username")
    password: SecretStr = Field(min_length=1, max_length=128)


class Account(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    email: EmailStr
    display_name: str
    avatar_url: str | None
    bio: str | None


class Token(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
