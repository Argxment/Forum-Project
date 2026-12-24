from fastapi import APIRouter

from app.api.v1.endpoints import auth, posts, users
from app.core.errors import Error

router = APIRouter()
router.include_router(auth.router)
for routes in (users.router, posts.router):
    router.include_router(
        routes, responses={code: {"model": Error} for code in (400, 401, 403, 404, 422)}
    )


@router.get("/health", tags=["System"])
def health() -> dict[str, str]:
    """Check API liveness independently of external services."""
    return {"status": "ok"}
