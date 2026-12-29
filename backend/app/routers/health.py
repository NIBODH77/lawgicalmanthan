from fastapi import APIRouter, Response, status

from app.config import get_settings
from app.database import check_db_connection
from app.schemas import HealthResponse

router = APIRouter(tags=["System"])


@router.get("/health", response_model=HealthResponse, summary="Async DB health check")
async def health_check(response: Response) -> HealthResponse:
    settings = get_settings()
    connected, error = await check_db_connection()
    if not connected:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return HealthResponse(
        status="ok" if connected else "degraded",
        app=settings.app_name,
        database_name=settings.database_name,
        database_connected=connected,
        error=error,
    )


@router.get("/firm-info", summary="LawGical Manthan practice metadata")
async def firm_info() -> dict:
    return {
        "firm": "LawGical Manthan Legal Consultancy",
        "website": "https://www.lawgicalmanthan.co.in",
        "principal_counsel": {
            "name": "Adv. Ritesh Kumar",
            "qualifications": ["B.E. (Telecom)", "MBA", "LL.B.", "PGD-Cyber Law (ILI)"],
            "designation": "Panel Counsel of Supreme Court (Union of India)",
            "enrolment_no": "D/2816/2020",
            "bar_association": "Supreme Court Bar Association of India",
        },
        "team": [
            {"name": "Adv. Ritesh Kumar", "enrolment_no": "D/2816/2020"},
            {"name": "Adv. Naresh Kumar", "enrolment_no": "UP/3565/1998"},
            {"name": "Adv. Gaurav Singh", "enrolment_no": "D/2325/2006"},
            {"name": "Adv. Ravi Ranjan", "enrolment_no": "D/1177/2007"},
            {"name": "Adv. Akhilesh Kumar", "enrolment_no": "BR/729/2018"},
            {"name": "Adv. Vijay Gautam", "enrolment_no": "UP/16890/2021"},
            {"name": "Adv. Chirantan Saha", "enrolment_no": "D/9743/2022"},
            {"name": "Adv. A N Prasad", "enrolment_no": "D/3179/2023"},
            {"name": "Adv. Sapan Kumar", "enrolment_no": "BR/3190/2023"},
            {"name": "Adv. Abhishek Ranjan", "enrolment_no": "D/7250/2024"},
            {"name": "Adv. Sahej Suri", "enrolment_no": "D/14199/2025"},
        ],
        "empanelments": [
            "Union of India (Supreme Court of India)",
            "BSNL Corporate",
            "IRCTC",
            "NIFTEM",
            "State Bank of India",
            "Indian Overseas Bank",
            "Canara Bank",
            "Punj Lloyd & Corporates",
        ],
        "contact": {
            "phone": "+91-9953557922",
            "emails": [
                "legalconsultantritesh@gmail.com",
                "ritesh.lawgicalmanthan@gmail.com",
            ],
        },
        "offices": [
            "D-8, Tower 4, Type 5, Kidwai Nagar East, New Delhi - 110023",
            "10B/110, Vasundhara, Ghaziabad, U.P. - 201012",
            "14, 1st Floor, Sunrise Mall, Sec 11, Vasundhara, Ghaziabad, U.P. - 201012",
            "G-1, Ground Floor, Tunna Palace, Ambedkar Path, Patna - 800014",
        ],
    }
