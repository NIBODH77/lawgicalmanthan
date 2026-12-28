from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin_key
from app.models import NewsletterSubscriber
from app.schemas import NewsletterCreate, NewsletterResponse

router = APIRouter(prefix="/newsletter", tags=["Newsletter"])


@router.post(
    "",
    response_model=NewsletterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Subscribe to legal updates",
)
async def subscribe_newsletter(
    payload: NewsletterCreate,
    db: AsyncSession = Depends(get_db),
) -> NewsletterResponse:
    normalized_email = str(payload.email).lower()
    result = await db.execute(
        select(NewsletterSubscriber).where(NewsletterSubscriber.email == normalized_email)
    )
    existing = result.scalar_one_or_none()

    if existing is not None:
        if not existing.is_active:
            existing.is_active = True
            await db.commit()
            await db.refresh(existing)
            msg = "Your email subscription has been reactivated."
        else:
            msg = "This email is already subscribed."
        return NewsletterResponse(
            id=existing.id,
            email=existing.email,
            is_active=existing.is_active,
            subscribed_at=existing.subscribed_at,
            message=msg,
        )

    subscriber = NewsletterSubscriber(email=normalized_email)
    db.add(subscriber)
    await db.commit()
    await db.refresh(subscriber)
    return NewsletterResponse(
        id=subscriber.id,
        email=subscriber.email,
        is_active=subscriber.is_active,
        subscribed_at=subscriber.subscribed_at,
        message="Subscribed successfully for legal updates.",
    )


@router.get(
    "",
    response_model=list[NewsletterResponse],
    dependencies=[Depends(require_admin_key)],
    summary="List newsletter subscribers",
)
async def list_subscribers(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> list[NewsletterSubscriber]:
    stmt = (
        select(NewsletterSubscriber)
        .order_by(NewsletterSubscriber.subscribed_at.desc())
        .limit(limit)
        .offset(offset)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())
