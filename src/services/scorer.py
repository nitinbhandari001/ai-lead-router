"""Lead scoring service: AI-first with heuristic fallback."""
from __future__ import annotations
import json
import re
import structlog
from src.models import LeadInput, ScoreResult, LeadSource
from src.services.ai import AIService

log = structlog.get_logger(__name__)

_FREEMAIL = {"gmail", "hotmail", "yahoo", "outlook", "live", "icloud", "aol"}

_SENIOR_TITLES = re.compile(
    r"\b(vp|vice president|director|cto|ceo|coo|cio|ciso|cfo|svp|evp|"
    r"head of|chief|founder|co-founder|partner|principal|president)\b",
    re.IGNORECASE,
)
_MID_TITLES = re.compile(r"\b(manager|lead|supervisor)\b", re.IGNORECASE)

_TARGET_INDUSTRIES = {
    "saas", "fintech", "technology", "enterprise software",
    "healthcare", "finance", "banking", "insurance",
}

_SOURCE_SCORES: dict[str, int] = {
    LeadSource.referral: 15,
    LeadSource.ycombinator: 15,
    LeadSource.linkedin: 10,
    LeadSource.website: 5,
    LeadSource.webinar: 5,
    LeadSource.event: 5,
    LeadSource.conference: 5,
    LeadSource.gartner: 10,
    LeadSource.product_hunt: 5,
}

_SIZE_SCORES: dict[str, int] = {
    "51-200": 5,
    "201-500": 10,
    "501-1000": 10,
    "1001-5000": 15,
    "5000+": 15,
}


def _heuristic(lead: LeadInput) -> ScoreResult:
    score = 0
    factors: list[str] = []

    # Email
    domain = lead.email.split("@")[-1].split(".")[0].lower() if "@" in lead.email else ""
    if domain not in _FREEMAIL:
        score += 10
        factors.append("business email")
    else:
        factors.append("freemail (penalty)")

    # Company
    if lead.company:
        score += 10
        factors.append("has company")

    # Phone
    if lead.phone:
        score += 10
        factors.append("has phone")

    # Company size
    if lead.company_size and lead.company_size in _SIZE_SCORES:
        pts = _SIZE_SCORES[lead.company_size]
        score += pts
        factors.append(f"company size {lead.company_size}")

    # Budget
    if lead.budget:
        if lead.budget > 50_000:
            score += 25
            factors.append(f"budget ${lead.budget:,.0f}")
        elif lead.budget > 10_000:
            score += 15
            factors.append(f"budget ${lead.budget:,.0f}")

    # Source
    src_pts = _SOURCE_SCORES.get(lead.source, 0)
    if src_pts:
        score += src_pts
        factors.append(f"source: {lead.source.value}")

    # Message
    if lead.message and len(lead.message) > 50:
        score += 10
        factors.append("detailed message")

    # UTM
    if lead.utm_campaign:
        score += 5
        factors.append("utm tracked")

    # Industry
    if lead.industry and lead.industry.lower() in _TARGET_INDUSTRIES:
        score += 10
        factors.append(f"target industry: {lead.industry}")

    # Title seniority
    if lead.title:
        if _SENIOR_TITLES.search(lead.title):
            score += 20
            factors.append(f"senior title: {lead.title}")
        elif _MID_TITLES.search(lead.title):
            score += 10
            factors.append(f"mid title: {lead.title}")

    score = min(score, 100)
    tier = "hot" if score >= 80 else "warm" if score >= 50 else "cold"
    return ScoreResult(score=score, tier=tier, factors=factors, reasoning="; ".join(factors))


_SYSTEM_PROMPT = """\
You are a B2B sales lead scorer. Score 0-100, assign tier hot/warm/cold.
Tier rules: >=80 hot, >=50 warm, <50 cold.
Consider: title seniority, company size, industry fit, data completeness, source quality.
Respond with valid JSON only:
{"score": <int>, "tier": "<hot|warm|cold>", "factors": ["..."], "reasoning": "<1-2 sentences>"}"""


class ScorerService:
    def __init__(self, ai: AIService) -> None:
        self._ai = ai

    async def score(self, lead: LeadInput) -> ScoreResult:
        user = json.dumps({
            "id": lead.id,
            "name": f"{lead.first_name} {lead.last_name}",
            "email": lead.email,
            "company": lead.company,
            "title": lead.title,
            "company_size": lead.company_size,
            "industry": lead.industry,
            "phone": bool(lead.phone),
            "source": lead.source.value,
            "utm_campaign": lead.utm_campaign,
            "message_length": len(lead.message or ""),
            "budget": lead.budget,
        })
        raw = self._ai.call_llm(_SYSTEM_PROMPT, user)
        if raw:
            try:
                cleaned = raw.strip()
                # strip markdown code fences if present
                if cleaned.startswith("```"):
                    cleaned = re.sub(r"^```[a-z]*\n?", "", cleaned)
                    cleaned = re.sub(r"\n?```$", "", cleaned)
                data = json.loads(cleaned)
                tier = str(data.get("tier", "cold")).lower()
                if tier not in ("hot", "warm", "cold"):
                    tier = "hot" if int(data["score"]) >= 80 else "warm" if int(data["score"]) >= 50 else "cold"
                factors = data.get("factors", [])
                if isinstance(factors, str):
                    factors = [factors]
                return ScoreResult(
                    score=int(data["score"]),
                    tier=tier,
                    factors=factors,
                    reasoning=str(data.get("reasoning", "")),
                    provider="ai",
                )
            except Exception as exc:
                log.warning("ai_score_parse_failed", error=str(exc), raw=raw[:200])
        return _heuristic(lead)
