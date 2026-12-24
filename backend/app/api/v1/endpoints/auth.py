from fastapi import APIRouter, Request

from app.core.dependencies import CurrentUser
from app.core.errors import Error
from app.core.security import issue_token
from app.db.session import DbSession
from app.schemas.auth import Account, Login, Register, Token
from app.services.auth import authenticate, register_user

router = APIRouter(
    prefix="/auth", tags=["Authentication"], responses={422: {"model": Error}}
)


@router.post("/register", status_code=201, responses={409: {"model": Error}})
def register(data: Register, db: DbSession) -> Account:
    return Account.model_validate(register_user(db, data))


@router.post("/login", responses={401: {"model": Error}})
def login(data: Login, db: DbSession, request: Request) -> Token:
    user = authenticate(db, data)
    return Token(access_token=issue_token(user.id, request.app.state.settings))


@router.get("/me", responses={401: {"model": Error}})
def me(user: CurrentUser) -> Account:
    return Account.model_validate(user)
