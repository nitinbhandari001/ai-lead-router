"""Google Sheets logger with CSV fallback."""
from __future__ import annotations
import csv
import pathlib
import structlog
from datetime import datetime
from src.models import LeadRecord

log = structlog.get_logger(__name__)

_CSV_PATH = pathlib.Path("data/leads_log.csv")
_CSV_HEADERS = [
    "id", "name", "email", "company", "title", "source",
    "score", "tier", "destination", "assigned_to", "processed_at",
]


def _row(record: LeadRecord) -> list:
    l = record.lead
    s = record.score
    r = record.routing
    return [
        l.id,
        f"{l.first_name} {l.last_name}",
        l.email,
        l.company or "",
        l.title or "",
        l.source.value,
        s.score if s else "",
        s.tier if s else "",
        r.destination if r else "",
        r.assigned_to if r else "",
        (record.processed_at or datetime.utcnow()).isoformat(),
    ]


class SheetsService:
    def __init__(self, sa_email: str, private_key: str, sheet_id: str) -> None:
        self._sa_email = sa_email
        self._private_key = private_key
        self._sheet_id = sheet_id
        self._ws = None
        if sa_email and private_key and sheet_id:
            try:
                import gspread
                from google.oauth2.service_account import Credentials
                creds_info = {
                    "type": "service_account",
                    "client_email": sa_email,
                    "private_key": private_key.replace("\\n", "\n"),
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
                scopes = [
                    "https://www.googleapis.com/auth/spreadsheets",
                    "https://www.googleapis.com/auth/drive",
                ]
                creds = Credentials.from_service_account_info(creds_info, scopes=scopes)
                gc = gspread.authorize(creds)
                self._ws = gc.open_by_key(sheet_id).sheet1
            except Exception as exc:
                log.warning("sheets_init_failed", error=str(exc))

    async def log_lead(self, record: LeadRecord) -> None:
        row = _row(record)
        if self._ws:
            try:
                self._ws.append_row(row)
                return
            except Exception as exc:
                log.warning("sheets_append_failed", error=str(exc))
        # CSV fallback
        _CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
        write_header = not _CSV_PATH.exists()
        with _CSV_PATH.open("a", newline="") as f:
            writer = csv.writer(f)
            if write_header:
                writer.writerow(_CSV_HEADERS)
            writer.writerow(row)
