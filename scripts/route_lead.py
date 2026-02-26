"""CLI: route a scored lead."""
from __future__ import annotations
import json, sys, argparse
from dotenv import load_dotenv

load_dotenv()


def main() -> None:
    parser = argparse.ArgumentParser(description="Route a lead based on score")
    parser.add_argument("--input", help="JSON with 'lead' and 'score' keys")
    args = parser.parse_args()
    data = json.loads(args.input) if args.input else json.load(sys.stdin)

    from src.models import LeadInput, ScoreResult
    from src.services.router import RouterService

    lead = LeadInput(**data["lead"])
    score = ScoreResult(**data["score"])
    router = RouterService()
    routing = router.route(lead, score)
    print(json.dumps(routing.model_dump()))


if __name__ == "__main__":
    main()
