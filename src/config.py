"""App configuration loaded from environment variables."""
from __future__ import annotations
import os
from dataclasses import dataclass, field
from functools import lru_cache
from dotenv import load_dotenv
import structlog
import logging

load_dotenv()


@dataclass(frozen=True)
class Settings:
    groq_api_key: str = field(default_factory=lambda: os.getenv("GROQ_API_KEY", ""))
    gemini_api_key: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY", ""))
    openrouter_api_key: str = field(default_factory=lambda: os.getenv("OPENROUTER_API_KEY", ""))
    slack_bot_token: str = field(default_factory=lambda: os.getenv("SLACK_BOT_TOKEN", ""))
    slack_channel_hot: str = field(default_factory=lambda: os.getenv("SLACK_CHANNEL_HOT", "leads-hot"))
    slack_channel_warm: str = field(default_factory=lambda: os.getenv("SLACK_CHANNEL_WARM", "leads-warm"))
    slack_channel_cold: str = field(default_factory=lambda: os.getenv("SLACK_CHANNEL_COLD", "leads-cold"))
    google_service_account_email: str = field(default_factory=lambda: os.getenv("GOOGLE_SERVICE_ACCOUNT_EMAIL", ""))
    google_private_key: str = field(default_factory=lambda: os.getenv("GOOGLE_PRIVATE_KEY", ""))
    google_sheets_id: str = field(default_factory=lambda: os.getenv("GOOGLE_SHEETS_ID", ""))
    app_host: str = field(default_factory=lambda: os.getenv("APP_HOST", "0.0.0.0"))
    app_port: int = field(default_factory=lambda: int(os.getenv("APP_PORT", "8001")))
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def configure_logging(level: str = "INFO") -> None:
    structlog.configure(
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(logging, level.upper(), logging.INFO)
        ),
        processors=[
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer(),
        ],
    )
