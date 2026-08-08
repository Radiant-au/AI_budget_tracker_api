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


def insert_transaction(data: dict[str, Any]) -> dict[str, Any]:
    result = _get_client().table("transactions").insert(data).execute()
    return result.data[0]


def query_transactions_by_month(year: int, month: int) -> list[dict[str, Any]]:
    start = date(year, month, 1)
    end = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
    result = (
        _get_client()
        .table("transactions")
        .select("*")
        .gte("transaction_date", start.isoformat())
        .lt("transaction_date", end.isoformat())
        .execute()
    )
    return result.data
