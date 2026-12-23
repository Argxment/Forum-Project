from pathlib import Path

from pydantic import (
    AnyHttpUrl,
    Field,
    PositiveInt,
    SecretStr,
    TypeAdapter,
    field_validator,
)
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    app_name: str = "SocialNetwork"
    app_env: str = "development"
    secret_key: SecretStr = Field(min_length=32)
    access_token_expire_minutes: PositiveInt = 30
    database_url: SecretStr
    cors_origins: str = "http://localhost:5173"

    @field_validator("cors_origins")
    @classmethod
    def validate_origins(cls, value: str) -> str:
        adapter = TypeAdapter(AnyHttpUrl)
        origins = []
        for item in value.split(","):
            if not item.strip():
                continue
            url = adapter.validate_python(item.strip())
            if (
                url.path != "/"
                or url.username
                or url.password
                or url.query
                or url.fragment
            ):
                raise ValueError(
                    "Expected an origin without credentials, path or query"
                )
            origins.append(str(url).rstrip("/"))
        return ",".join(origins)
