"""Shared test fixtures."""
from __future__ import annotations
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from src.models import LeadInput, LeadSource
from src.services.ai import AIService


@pytest.fixture
def sample_lead() -> LeadInput:
    return LeadInput(
        id="lead_vp_001",
        first_name="Sarah",
        last_name="Chen",
        email="sarah.chen@enterprise.io",
        company="Enterprise Corp",
        title="VP of Engineering",
        company_size=1200,
        industry="SaaS",
        phone="+1-415-555-0001",
        source=LeadSource.referral,
        utm_campaign="q1-referral",
        message="We are looking for a solution to scale our engineering team. Budget approved.",
        budget=75000.0,
    )


@pytest.fixture
def sample_lead_cold() -> LeadInput:
    return LeadInput(
        id="lead_student_001",
        first_name="Jake",
        last_name="Smith",
        email="jsmith@gmail.com",
        company=None,
        title="Student",
        company_size=None,
        industry="Education",
        phone=None,
        source=LeadSource.organic,
    )


@pytest.fixture
def mock_ai() -> AIService:
    """AI service with no providers (forces heuristic fallback)."""
    return AIService(providers=[])


@pytest_asyncio.fixture
async def async_client():
    from src.app import create_app
    app = create_app()
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            yield client
