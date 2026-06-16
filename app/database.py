from datetime import date
from typing import Any

from supabase import Client, create_client

from app.config import settings

_client: Client | None = None


def _get_client() -> Client:
    global _client
    if _client is None:
        _client = create_client(settings.supabase_url, settings.supabase_key)
    return _client


def insert_expense(data: dict[str, Any]) -> dict[str, Any]:
    result = _get_client().table("expenses").insert(data).execute()
    return result.data[0]


def query_expenses_by_month(year: int, month: int) -> list[dict[str, Any]]:
    start = date(year, month, 1)
    if month == 12:
        end = date(year + 1, 1, 1)
    else:
        end = date(year, month + 1, 1)
    result = (
        _get_client()
        .table("expenses")
        .select("*")
        .gte("date", start.isoformat())
        .lt("date", end.isoformat())
        .execute()
    )
    return result.data
