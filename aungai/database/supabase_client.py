from __future__ import annotations

from typing import Any

from supabase import Client, create_client

from ..config import AppSettings


class SupabaseService:
    def __init__(self, settings: AppSettings) -> None:
        self.enabled = bool(settings.supabase_url and settings.supabase_service_role_key)
        self._client: Client | None = None
        if self.enabled:
            self._client = create_client(settings.supabase_url, settings.supabase_service_role_key)  # type: ignore[arg-type]

    @property
    def client(self) -> Client:
        if not self._client:
            raise RuntimeError("Supabase not configured. Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY.")
        return self._client

    def insert(self, table: str, payload: dict[str, Any]) -> dict[str, Any]:
        data = self.client.table(table).insert(payload).execute().data
        return data[0] if data else {}

    def update(self, table: str, filters: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        query = self.client.table(table).update(payload)
        for k, v in filters.items():
            query = query.eq(k, v)
        data = query.execute().data
        return data[0] if data else {}

    def select_one(self, table: str, filters: dict[str, Any]) -> dict[str, Any] | None:
        query = self.client.table(table).select("*")
        for k, v in filters.items():
            query = query.eq(k, v)
        data = query.limit(1).execute().data
        return data[0] if data else None

    def select_many(self, table: str, limit: int = 20) -> list[dict[str, Any]]:
        data = self.client.table(table).select("*").order("created_at", desc=True).limit(limit).execute().data
        return data or []

