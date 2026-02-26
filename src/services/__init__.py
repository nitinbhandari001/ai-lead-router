"""Service container — wires all services together."""
from __future__ import annotations
from src.config import Settings
from src.services.ai import AIService
from src.services.scorer import ScorerService
from src.services.router import RouterService
from src.services.notifier import NotifierService
from src.services.sheets import SheetsService
from src.storage.memory import MemoryStore


class ServiceContainer:
    def __init__(self, settings: Settings) -> None:
        self.ai = AIService.from_settings(settings)
        self.scorer = ScorerService(self.ai)
        self.router = RouterService()
        self.notifier = NotifierService(
            slack_token=settings.slack_bot_token,
            channels_map={
                "hot": settings.slack_channel_hot,
                "warm": settings.slack_channel_warm,
                "cold": settings.slack_channel_cold,
            },
        )
        self.sheets = SheetsService(
            sa_email=settings.google_service_account_email,
            private_key=settings.google_private_key,
            sheet_id=settings.google_sheets_id,
        )
        self.store = MemoryStore()
