"""Scorer tests."""
from __future__ import annotations
import pytest
from src.models import LeadInput, LeadSource
from src.services.scorer import ScorerService, _heuristic


def test_hot_profile_scores_high(sample_lead, mock_ai):
    result = _heuristic(sample_lead)
    assert result.score >= 80
    assert result.tier == "hot"


def test_cold_profile_scores_low(sample_lead_cold, mock_ai):
    result = _heuristic(sample_lead_cold)
    assert result.score < 50
    assert result.tier == "cold"


def test_heuristic_fallback_returns_score(sample_lead, mock_ai):
    scorer = ScorerService(mock_ai)
    import asyncio
    result = asyncio.run(scorer.score(sample_lead))
    assert 0 <= result.score <= 100
    assert result.tier in ("hot", "warm", "cold")
    assert result.provider == "heuristic"


def test_tier_boundary_80_is_hot():
    lead = LeadInput(
        id="t1", first_name="A", last_name="B", email="a@company.com",
        company="Corp", title="VP of Sales", company_size=1200,
        industry="SaaS", phone="+1-555-0001", source=LeadSource.referral,
        utm_campaign="test", budget=60000.0,
    )
    result = _heuristic(lead)
    assert result.tier == "hot"
    assert result.score >= 80


def test_tier_boundary_49_is_cold():
    lead = LeadInput(
        id="t2", first_name="A", last_name="B", email="a@gmail.com",
        source=LeadSource.organic,
    )
    result = _heuristic(lead)
    assert result.tier == "cold"


def test_company_size_normalization():
    lead = LeadInput(
        id="t3", first_name="A", last_name="B", email="a@co.com",
        company_size=500, source=LeadSource.website,
    )
    assert lead.company_size == "201-500"
