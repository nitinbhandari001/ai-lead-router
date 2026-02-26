"""CLI: score a single lead via ScorerService."""
from __future__ import annotations
import asyncio, json, sys, argparse
from dotenv import load_dotenv

load_dotenv()


def main() -> None:
    parser = argparse.ArgumentParser(description="Score a lead 0-100")
    parser.add_argument("--lead-json", help="JSON string of lead data")
    args = parser.parse_args()
    data = json.loads(args.lead_json) if args.lead_json else json.load(sys.stdin)

    from src.config import get_settings
    from src.models import LeadInput
    from src.services.ai import AIService
    from src.services.scorer import ScorerService

    settings = get_settings()
    ai = AIService.from_settings(settings)
    scorer = ScorerService(ai)
    lead = LeadInput(**data)
    result = asyncio.run(scorer.score(lead))
    print(json.dumps(result.model_dump()))


if __name__ == "__main__":
    main()
