"""Route a scored lead to the appropriate sales queue."""
from __future__ import annotations
import json, sys, argparse
from typing import Any
from dotenv import load_dotenv

load_dotenv()

ROUTING_RULES = {
    "hot":  {"min_score": 75, "destination": "enterprise_sales", "sla_hours": 1},
    "warm": {"min_score": 40, "destination": "smb_sales",        "sla_hours": 24},
    "cold": {"min_score": 0,  "destination": "nurture_sequence",  "sla_hours": 72},
}


def route_lead(lead: dict[str, Any], score_result: dict[str, Any]) -> dict[str, Any]:
    """Determine routing based on score tier.

    Args:
        lead: Original lead data.
        score_result: Output of score_lead().

    Returns:
        Dict with destination, sla_hours, assigned_to, notification_channels.
    """
    raise NotImplementedError("TODO")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input")
    args = parser.parse_args()
    data = json.loads(args.input) if args.input else json.load(sys.stdin)
    print(json.dumps(route_lead(data.get("lead", {}), data.get("score_result", {}))))


if __name__ == "__main__":
    main()
