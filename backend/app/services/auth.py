from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import passwords
from app.models.user import User
from app.schemas.auth import Login, Register


def register_user(db: Session, data: Register) -> User:
    user = User(
        username=data.username.lower(),
        email=data.email.lower(),
        display_name=data.display_name or data.username,
        password_hash=passwords.hash(data.password.get_secret_value()),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if (
            getattr(exc.orig, "sqlstate", None) == "23505"
            or getattr(exc.orig, "sqlite_errorname", None) == "SQLITE_CONSTRAINT_UNIQUE"
        ):
            raise HTTPException(409, "Email or username already taken") from None
        raise
    return user


def authenticate(db: Session, data: Login) -> User:
    login = data.login.strip().lower()
    column = User.email if "@" in login else User.username
    user = db.scalar(select(User).where(column == login))
    if user is None or not passwords.verify(
        data.password.get_secret_value(), user.password_hash
    ):
        raise HTTPException(
            401, "Invalid login or password", headers={"WWW-Authenticate": "Bearer"}
        )
    return user
