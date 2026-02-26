"""API integration tests."""
from __future__ import annotations
import pytest


_HOT_LEAD = {
    "id": "api_test_hot",
    "first_name": "Elena",
    "last_name": "Rodriguez",
    "email": "elena@company.io",
    "company": "Enterprise Corp",
    "title": "CTO",
    "company_size": 2000,
    "industry": "SaaS",
    "phone": "+1-555-0001",
    "source": "referral",
    "utm_campaign": "test",
    "budget": 80000,
}


async def test_health(async_client):
    resp = await async_client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "leads_processed" in data


async def test_process_lead_returns_200(async_client):
    resp = await async_client.post("/api/leads/process", json=_HOT_LEAD)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == "api_test_hot"
    assert data["tier"] in ("hot", "warm", "cold")
    assert isinstance(data["score"], int)
    assert data["destination"] is not None


async def test_list_leads(async_client):
    await async_client.post("/api/leads/process", json={**_HOT_LEAD, "id": "list_test"})
    resp = await async_client.get("/api/leads")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
    assert len(resp.json()) >= 1


async def test_get_by_id(async_client):
    await async_client.post("/api/leads/process", json={**_HOT_LEAD, "id": "get_test"})
    resp = await async_client.get("/api/leads/get_test")
    assert resp.status_code == 200
    assert resp.json()["id"] == "get_test"


async def test_get_unknown_id_returns_404(async_client):
    resp = await async_client.get("/api/leads/does_not_exist_xyz")
    assert resp.status_code == 404
