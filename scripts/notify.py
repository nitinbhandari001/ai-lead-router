"""CLI: notify a routed lead via Slack/log."""
from __future__ import annotations
import asyncio, json, sys, argparse
from dotenv import load_dotenv

load_dotenv()


def main() -> None:
    parser = argparse.ArgumentParser(description="Notify about a routed lead")
    parser.add_argument("--input", help="JSON with 'lead', 'score', 'routing' keys")
    args = parser.parse_args()
    data = json.loads(args.input) if args.input else json.load(sys.stdin)

    from src.config import get_settings
    from src.models import LeadInput, ScoreResult, RoutingDecision
    from src.services.notifier import NotifierService

    settings = get_settings()
    notifier = NotifierService(
        slack_token=settings.slack_bot_token,
        channels_map={
            "hot": settings.slack_channel_hot,
            "warm": settings.slack_channel_warm,
            "cold": settings.slack_channel_cold,
        },
    )
    lead = LeadInput(**data["lead"])
    score = ScoreResult(**data["score"])
    routing = RoutingDecision(**data["routing"])
    ts = asyncio.run(notifier.notify(lead, score, routing))
    print(json.dumps({"ts": ts}))


if __name__ == "__main__":
    main()
