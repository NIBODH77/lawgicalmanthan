from collections.abc import AsyncGenerator
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

from httpx import ASGITransport, AsyncClient
import pytest

from app.database import get_db
from app.main import app
from app.models import ConsultationInquiry, NewsletterSubscriber


class FakeResult:
    def __init__(self, scalar=None, scalars_list=None):
        self._scalar = scalar
        self._scalars_list = scalars_list or []

    def scalar_one_or_none(self):
        return self._scalar

    def scalars(self):
        class _Scalars:
            def __init__(self, items):
                self._items = items

            def all(self):
                return self._items

        return _Scalars(self._scalars_list)


@pytest.fixture
def fake_db_store():
    return {"inquiries": [], "subscribers": []}


@pytest.fixture
def override_db(fake_db_store):
    async def _fake_get_db() -> AsyncGenerator[MagicMock, None]:
        session = MagicMock()

        def _add(obj):
            if isinstance(obj, ConsultationInquiry):
                obj.id = len(fake_db_store["inquiries"]) + 1
                obj.status = obj.status or "new"
                obj.created_at = datetime.now(timezone.utc)
                fake_db_store["inquiries"].append(obj)
            elif isinstance(obj, NewsletterSubscriber):
                obj.id = len(fake_db_store["subscribers"]) + 1
                obj.is_active = True
                obj.subscribed_at = datetime.now(timezone.utc)
                fake_db_store["subscribers"].append(obj)

        async def _execute(stmt):
            sql_text = str(stmt)
            if "FROM consultation_inquiries" in sql_text:
                if "WHERE consultation_inquiries.id =" in sql_text:
                    item = fake_db_store["inquiries"][0] if fake_db_store["inquiries"] else None
                    return FakeResult(scalar=item)
                return FakeResult(scalars_list=list(fake_db_store["inquiries"]))
            if "FROM newsletter_subscribers" in sql_text:
                if "WHERE newsletter_subscribers.email =" in sql_text:
                    email_param = list(stmt.compile().params.values())[0]
                    match = next(
                        (s for s in fake_db_store["subscribers"] if s.email == email_param),
                        None,
                    )
                    return FakeResult(scalar=match)
                return FakeResult(scalars_list=list(fake_db_store["subscribers"]))
            return FakeResult()

        session.add = MagicMock(side_effect=_add)
        session.execute = AsyncMock(side_effect=_execute)
        session.commit = AsyncMock()
        session.refresh = AsyncMock()
        yield session

    app.dependency_overrides[get_db] = _fake_get_db
    yield
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_firm_info_and_frontend_security():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://testserver"
    ) as client:
        info = await client.get("/api/firm-info")
        assert info.status_code == 200
        assert info.json()["principal_counsel"]["enrolment_no"] == "D/2878/2020"

        # Ensure backend/.env is never exposed via static routing
        env_resp = await client.get("/backend/.env")
        assert env_resp.status_code == 404

        home_resp = await client.get("/")
        assert home_resp.status_code == 200
        assert "LawGical Manthan" in home_resp.text


@pytest.mark.asyncio
async def test_create_and_update_inquiry(override_db):
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://testserver"
    ) as client:
        payload = {
            "name": "Test Client",
            "email": "client@example.com",
            "phone": "+91-9953557922",
            "address": "New Delhi",
            "message": "Need consultation regarding a Supreme Court SLP.",
            "source_page": "contact-us",
        }
        create_resp = await client.post("/api/inquiries", json=payload)
        assert create_resp.status_code == 201
        created = create_resp.json()
        assert created["id"] == 1
        assert created["status"] == "new"

        list_resp = await client.get("/api/inquiries")
        assert list_resp.status_code == 200
        assert len(list_resp.json()) == 1

        patch_resp = await client.patch(
            "/api/inquiries/1/status", json={"status": "reviewed"}
        )
        assert patch_resp.status_code == 200
        assert patch_resp.json()["status"] == "reviewed"


@pytest.mark.asyncio
async def test_newsletter_subscribe_and_deduplicate(override_db):
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://testserver"
    ) as client:
        first = await client.post(
            "/api/newsletter", json={"email": "Advocate.Test@Example.com"}
        )
        assert first.status_code == 201
        assert first.json()["email"] == "advocate.test@example.com"
        assert "Subscribed" in first.json()["message"]

        duplicate = await client.post(
            "/api/newsletter", json={"email": "advocate.test@example.com"}
        )
        assert duplicate.status_code == 201
        assert duplicate.json()["message"] == "This email is already subscribed."
