"""Rule-based lead routing."""
from __future__ import annotations
from src.models import LeadInput, ScoreResult, RoutingDecision

_ROUTING_TABLE = {
    "hot":  dict(destination="senior_rep_queue",  assigned_to="senior_rep",  sla_hours=1,  notification_channels=["slack", "email"]),
    "warm": dict(destination="mid_rep_queue",     assigned_to="mid_rep",     sla_hours=24, notification_channels=["slack"]),
    "cold": dict(destination="nurture_queue",     assigned_to="nurture_seq", sla_hours=72, notification_channels=["email"]),
}


class RouterService:
    def route(self, lead: LeadInput, score: ScoreResult) -> RoutingDecision:
        tier = score.tier.lower()
        if tier not in _ROUTING_TABLE:
            tier = "cold"
        cfg = _ROUTING_TABLE[tier]
        return RoutingDecision(tier=tier, **cfg)
