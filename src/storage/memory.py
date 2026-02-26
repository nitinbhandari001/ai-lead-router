"""In-memory lead store. Replace with PostgreSQL for production."""
from __future__ import annotations
import asyncio
from typing import Optional
from src.models import LeadRecord


class MemoryStore:
    def __init__(self) -> None:
        self._store: dict[str, LeadRecord] = {}
        self._lock = asyncio.Lock()

    async def save(self, record: LeadRecord) -> None:
        async with self._lock:
            self._store[record.lead.id] = record

    async def get(self, lead_id: str) -> Optional[LeadRecord]:
        async with self._lock:
            return self._store.get(lead_id)

    async def list_all(self) -> list[LeadRecord]:
        async with self._lock:
            return list(self._store.values())

    async def count(self) -> int:
        async with self._lock:
            return len(self._store)

    async def get_by_tier(self, tier: str) -> list[LeadRecord]:
        async with self._lock:
            return [
                r for r in self._store.values()
                if r.score and r.score.tier.lower() == tier.lower()
            ]
