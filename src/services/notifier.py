"""Slack notifier with structlog fallback."""
from __future__ import annotations
from typing import Optional
import structlog
from src.models import LeadInput, ScoreResult, RoutingDecision

log = structlog.get_logger(__name__)

_TIER_EMOJI = {"hot": "🔥", "warm": "🌤️", "cold": "❄️"}


class NotifierService:
    def __init__(self, slack_token: str, channels_map: dict[str, str]) -> None:
        self._token = slack_token
        self._channels = channels_map
        self._client = None
        if slack_token:
            try:
                from slack_sdk import WebClient
                self._client = WebClient(token=slack_token)
            except Exception:
                pass

    async def notify(self, lead: LeadInput, score: ScoreResult, routing: RoutingDecision) -> Optional[str]:
        tier = score.tier.lower()
        emoji = _TIER_EMOJI.get(tier, "📋")
        channel = self._channels.get(tier, "#leads")
        text = (
            f"{emoji} *New {tier.upper()} lead*\n"
            f"*Name:* {lead.first_name} {lead.last_name}\n"
            f"*Company:* {lead.company or 'N/A'} | *Title:* {lead.title or 'N/A'}\n"
            f"*Email:* {lead.email}\n"
            f"*Score:* {score.score}/100 | *Assigned:* {routing.assigned_to}\n"
            f"*SLA:* {routing.sla_hours}h | *Source:* {lead.source.value}"
        )
        if self._client:
            try:
                blocks = [
                    {"type": "section", "text": {"type": "mrkdwn", "text": text}},
                    {"type": "divider"},
                    {
                        "type": "context",
                        "elements": [
                            {"type": "mrkdwn", "text": f"Factors: {', '.join(score.factors[:5]) or 'N/A'}"}
                        ],
                    },
                ]
                resp = self._client.chat_postMessage(channel=channel, text=text, blocks=blocks)
                return resp.get("ts")
            except Exception as exc:
                log.warning("slack_notify_failed", error=str(exc))
        log.info("lead_notification", tier=tier, name=f"{lead.first_name} {lead.last_name}",
                 score=score.score, channel=channel)
        return None
