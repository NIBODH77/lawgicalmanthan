from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin_key
from app.models import ConsultationInquiry
from app.schemas import InquiryCreate, InquiryResponse, InquiryStatusUpdate

router = APIRouter(prefix="/inquiries", tags=["Consultation Inquiries"])


@router.post(
    "",
    response_model=InquiryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a consultation or contact inquiry",
)
async def create_inquiry(
    payload: InquiryCreate,
    db: AsyncSession = Depends(get_db),
) -> ConsultationInquiry:
    inquiry = ConsultationInquiry(
        name=payload.name,
        email=str(payload.email).lower(),
        phone=payload.phone,
        address=payload.address,
        message=payload.message,
        source_page=payload.source_page,
    )
    db.add(inquiry)
    await db.commit()
    await db.refresh(inquiry)
    return inquiry


@router.get(
    "",
    response_model=list[InquiryResponse],
    dependencies=[Depends(require_admin_key)],
    summary="List consultation inquiries",
)
async def list_inquiries(
    status_filter: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> list[ConsultationInquiry]:
    stmt = select(ConsultationInquiry).order_by(ConsultationInquiry.created_at.desc())
    if status_filter:
        stmt = stmt.where(ConsultationInquiry.status == status_filter)
    stmt = stmt.limit(limit).offset(offset)
    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.patch(
    "/{inquiry_id}/status",
    response_model=InquiryResponse,
    dependencies=[Depends(require_admin_key)],
    summary="Update consultation inquiry status",
)
async def update_inquiry_status(
    inquiry_id: int,
    payload: InquiryStatusUpdate,
    db: AsyncSession = Depends(get_db),
) -> ConsultationInquiry:
    result = await db.execute(
        select(ConsultationInquiry).where(ConsultationInquiry.id == inquiry_id)
    )
    inquiry = result.scalar_one_or_none()
    if inquiry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Inquiry {inquiry_id} not found.",
        )
    inquiry.status = payload.status
    await db.commit()
    await db.refresh(inquiry)
    return inquiry
