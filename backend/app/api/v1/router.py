from fastapi import APIRouter

router = APIRouter()


@router.get("/health", tags=["System"])
def health() -> dict[str, str]:
    """Check API liveness independently of external services."""
    return {"status": "ok"}
