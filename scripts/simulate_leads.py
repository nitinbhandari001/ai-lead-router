"""Simulate leads: POST sample_leads.json to FastAPI or n8n webhook."""
from __future__ import annotations
import argparse, json, pathlib, time
import httpx


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulate lead ingestion")
    parser.add_argument("--target", choices=["api", "n8n"], default="api")
    parser.add_argument("--count", type=int, default=0, help="0=all")
    parser.add_argument("--base-url", default="http://localhost:8001")
    parser.add_argument("--delay", type=float, default=0.2, help="seconds between requests")
    args = parser.parse_args()

    data_path = pathlib.Path(__file__).parent.parent / "data" / "sample_leads.json"
    leads: list[dict] = json.loads(data_path.read_text())
    if args.count:
        leads = leads[: args.count]

    if args.target == "api":
        url = f"{args.base_url}/api/leads/process"
    else:
        url = f"{args.base_url}/webhook/lead-router"

    tiers: dict[str, int] = {"hot": 0, "warm": 0, "cold": 0, "error": 0}
    print(f"Posting {len(leads)} leads to {url}")

    with httpx.Client(timeout=30) as client:
        for lead in leads:
            try:
                resp = client.post(url, json=lead)
                resp.raise_for_status()
                tier = resp.json().get("tier", "unknown")
                tiers[tier] = tiers.get(tier, 0) + 1
                print(f"  {lead['id']} -> {tier} (score {resp.json().get('score')})")
            except Exception as exc:
                tiers["error"] += 1
                print(f"  {lead['id']} -> ERROR: {exc}")
            time.sleep(args.delay)

    print(f"\nSummary: hot={tiers['hot']} warm={tiers['warm']} cold={tiers['cold']} errors={tiers['error']}")


if __name__ == "__main__":
    main()
