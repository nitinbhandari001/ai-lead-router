"""Score an inbound lead 0-100 using Claude AI."""
from __future__ import annotations
import json, sys, argparse
from typing import Any
from dotenv import load_dotenv
import anthropic

load_dotenv()

SCORING_PROMPT = """You are a B2B sales lead scorer. Score 0-100.
Consider: title seniority, company size, industry fit, completeness, engagement.
Return JSON only: {{"score": <int>, "tier": "<hot|warm|cold>", "reasoning": "<1-2 sentences>"}}
Lead: {{lead_json}}"""


def score_lead(lead: dict[str, Any]) -> dict[str, Any]:
    """Score a lead with Claude. Returns score/tier/reasoning dict."""
    raise NotImplementedError("TODO")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lead-json")
    args = parser.parse_args()
    lead = json.loads(args.lead_json) if args.lead_json else json.load(sys.stdin)
    print(json.dumps(score_lead(lead)))


if __name__ == "__main__":
    main()
