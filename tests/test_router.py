"""Router tests."""
from __future__ import annotations
import pytest
from src.models import LeadInput, ScoreResult, LeadSource
from src.services.router import RouterService


@pytest.fixture
def router():
    return RouterService()


def _lead(lid="l1"):
    return LeadInput(id=lid, first_name="A", last_name="B", email="a@b.com", source=LeadSource.website)


def test_hot_routes_to_senior_rep(router):
    score = ScoreResult(score=85, tier="hot")
    routing = router.route(_lead(), score)
    assert routing.destination == "senior_rep_queue"
    assert routing.assigned_to == "senior_rep"
    assert routing.sla_hours == 1


def test_cold_routes_to_nurture(router):
    score = ScoreResult(score=30, tier="cold")
    routing = router.route(_lead(), score)
    assert routing.destination == "nurture_queue"
    assert routing.sla_hours == 72


def test_boundary_unknown_tier_defaults_cold(router):
    score = ScoreResult(score=50, tier="unknown")
    routing = router.route(_lead(), score)
    assert routing.tier == "cold"
