from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .supabase_client import SupabaseService


def _utc_now() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


class BaseRepository:
    def __init__(self, db: SupabaseService, table_name: str) -> None:
        self._db = db
        self._table = table_name

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        payload.setdefault("created_at", _utc_now())
        return self._db.insert(self._table, payload)


class TaskRepository(BaseRepository):
    def __init__(self, db: SupabaseService) -> None:
        super().__init__(db, "tasks")

    def get(self, task_id: str) -> dict[str, Any] | None:
        return self._db.select_one(self._table, {"id": task_id})

    def update_status(self, task_id: str, status: str) -> dict[str, Any]:
        return self._db.update(self._table, {"id": task_id}, {"status": status, "updated_at": _utc_now()})

    def update_plan(self, task_id: str, plan: dict[str, Any]) -> dict[str, Any]:
        return self._db.update(self._table, {"id": task_id}, {"plan": plan, "updated_at": _utc_now()})

    def latest(self, limit: int = 20) -> list[dict[str, Any]]:
        return self._db.select_many(self._table, limit=limit)


class ApprovalRepository(BaseRepository):
    def __init__(self, db: SupabaseService) -> None:
        super().__init__(db, "approvals")

    def get_by_task_id(self, task_id: str) -> dict[str, Any] | None:
        return self._db.select_one(self._table, {"task_id": task_id})

    def update_by_task_id(self, task_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        payload["updated_at"] = _utc_now()
        return self._db.update(self._table, {"task_id": task_id}, payload)

    def pending(self, limit: int = 20) -> list[dict[str, Any]]:
        # SupabaseService currently returns latest ordered rows. Filter client side for simplicity.
        return [x for x in self._db.select_many(self._table, limit=limit) if x.get("status") == "pending"]


class LogRepository(BaseRepository):
    def __init__(self, db: SupabaseService) -> None:
        super().__init__(db, "logs")

    def write(self, task_id: str, level: str, message: str, metadata: dict[str, Any] | None = None) -> dict[str, Any]:
        return self.create(
            {
                "task_id": task_id,
                "level": level,
                "message": message,
                "metadata": metadata or {},
            }
        )

    def latest(self, limit: int = 20) -> list[dict[str, Any]]:
        return self._db.select_many(self._table, limit=limit)


class MemoryRepository(BaseRepository):
    def __init__(self, db: SupabaseService) -> None:
        super().__init__(db, "memory")

    def add(self, user_id: str, key: str, value: dict[str, Any]) -> dict[str, Any]:
        return self.create({"user_id": user_id, "key": key, "value": value})

    def get(self, user_id: str, key: str) -> dict[str, Any] | None:
        return self._db.select_one(self._table, {"user_id": user_id, "key": key})


class SettingsRepository(BaseRepository):
    def __init__(self, db: SupabaseService) -> None:
        super().__init__(db, "settings")

    def get(self, user_id: str, name: str) -> dict[str, Any] | None:
        return self._db.select_one(self._table, {"user_id": user_id, "name": name})

    def set(self, user_id: str, name: str, value: Any) -> dict[str, Any]:
        existing = self.get(user_id, name)
        if existing:
            return self._db.update(
                self._table, {"user_id": user_id, "name": name}, {"value": value, "updated_at": _utc_now()}
            )
        return self.create({"user_id": user_id, "name": name, "value": value})

