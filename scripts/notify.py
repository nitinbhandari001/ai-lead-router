"""Send lead notifications via Slack and log to Google Sheets."""
from __future__ import annotations
import os, json, argparse
from typing import Any
from dotenv import load_dotenv
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

load_dotenv()


def format_slack_message(lead: dict[str, Any], score_result: dict[str, Any], routing: dict[str, Any]) -> str:
    """Build Slack message for a routed lead."""
    raise NotImplementedError("TODO")


def send_slack_notification(channel: str, message: str, lead: dict[str, Any], score_result: dict[str, Any]) -> str:
    """Send Slack notification. Returns message ts."""
    raise NotImplementedError("TODO")


def log_to_sheets(lead: dict[str, Any], score_result: dict[str, Any], routing: dict[str, Any]) -> None:
    """Append lead record to Google Sheets log."""
    raise NotImplementedError("TODO")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    args = parser.parse_args()
    data = json.loads(args.input)
    msg = format_slack_message(data["lead"], data["score_result"], data["routing"])
    send_slack_notification(os.getenv("SLACK_CHANNEL_LEADS", "#leads"), msg, data["lead"], data["score_result"])
    log_to_sheets(data["lead"], data["score_result"], data["routing"])


if __name__ == "__main__":
    main()
