from fastapi import Header, HTTPException, status

from app.config import get_settings


async def require_admin_key(
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> None:
    """Protect admin read/update endpoints when ADMIN_API_KEY is configured."""
    settings = get_settings()
    if settings.admin_api_key and x_api_key != settings.admin_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-API-Key header.",
        )
