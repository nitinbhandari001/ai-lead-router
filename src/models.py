"""Pydantic models for lead routing pipeline."""
from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, field_validator, model_validator


class LeadSource(str, Enum):
    website = "website"
    referral = "referral"
    linkedin = "linkedin"
    organic = "organic"
    webinar = "webinar"
    event = "event"
    trade_show = "trade_show"
    facebook_ads = "facebook_ads"
    google = "google"
    ycombinator = "ycombinator"
    gartner = "gartner"
    product_hunt = "product_hunt"
    twitter = "twitter"
    cold_outbound = "cold_outbound"
    spam = "spam"
    conference = "conference"
    other = "other"


class LeadStatus(str, Enum):
    new = "new"
    scoring = "scoring"
    scored = "scored"
    routed = "routed"
    contacted = "contacted"
    qualified = "qualified"
    disqualified = "disqualified"


def _bucket_company_size(v: int | str | None) -> str | None:
    if v is None:
        return None
    if isinstance(v, str):
        return v  # already bucketed
    n = int(v)
    if n <= 10:
        return "1-10"
    elif n <= 50:
        return "11-50"
    elif n <= 200:
        return "51-200"
    elif n <= 500:
        return "201-500"
    elif n <= 1000:
        return "501-1000"
    elif n <= 5000:
        return "1001-5000"
    else:
        return "5000+"


_SOURCE_MAP = {
    "trade-show": "trade_show",
    "facebook-ads": "facebook_ads",
    "product-hunt": "product_hunt",
    "cold-outbound": "cold_outbound",
    "web_form": "website",
    "web-form": "website",
}


class LeadInput(BaseModel):
    id: str
    first_name: str
    last_name: str
    email: str
    company: Optional[str] = None
    title: Optional[str] = None
    company_size: Optional[str] = None
    industry: Optional[str] = None
    phone: Optional[str] = None
    source: LeadSource = LeadSource.other
    utm_campaign: Optional[str] = None
    message: Optional[str] = None
    budget: Optional[float] = None
    status: LeadStatus = LeadStatus.new

    @field_validator("company_size", mode="before")
    @classmethod
    def bucket_size(cls, v):
        return _bucket_company_size(v)

    @field_validator("source", mode="before")
    @classmethod
    def normalize_source(cls, v):
        if v is None:
            return LeadSource.other
        s = str(v).strip().lower()
        s = _SOURCE_MAP.get(s, s)
        try:
            return LeadSource(s)
        except ValueError:
            return LeadSource.other


class ScoreResult(BaseModel):
    score: int
    tier: str  # hot / warm / cold
    factors: list[str] = []
    reasoning: str = ""
    provider: str = "heuristic"


class RoutingDecision(BaseModel):
    tier: str
    destination: str
    assigned_to: str
    sla_hours: int
    notification_channels: list[str] = []


class LeadRecord(BaseModel):
    lead: LeadInput
    score: Optional[ScoreResult] = None
    routing: Optional[RoutingDecision] = None
    processed_at: Optional[datetime] = None


class LeadResponse(BaseModel):
    id: str
    first_name: str
    last_name: str
    email: str
    company: Optional[str]
    title: Optional[str]
    status: LeadStatus
    score: Optional[int]
    tier: Optional[str]
    destination: Optional[str]
    assigned_to: Optional[str]
    processed_at: Optional[datetime]

    @classmethod
    def from_record(cls, record: LeadRecord) -> "LeadResponse":
        return cls(
            id=record.lead.id,
            first_name=record.lead.first_name,
            last_name=record.lead.last_name,
            email=record.lead.email,
            company=record.lead.company,
            title=record.lead.title,
            status=record.lead.status,
            score=record.score.score if record.score else None,
            tier=record.score.tier if record.score else None,
            destination=record.routing.destination if record.routing else None,
            assigned_to=record.routing.assigned_to if record.routing else None,
            processed_at=record.processed_at,
        )


class HealthResponse(BaseModel):
    status: str
    version: str
    leads_processed: int
