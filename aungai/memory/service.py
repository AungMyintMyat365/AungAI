from __future__ import annotations

from typing import Any

from ..database.repositories import MemoryRepository


class MemoryService:
    def __init__(self, repo: MemoryRepository) -> None:
        self._repo = repo

    def put(self, user_id: str, key: str, value: dict[str, Any]) -> dict[str, Any]:
        return self._repo.add(user_id, key, value)

    def get(self, user_id: str, key: str) -> dict[str, Any] | None:
        return self._repo.get(user_id, key)

