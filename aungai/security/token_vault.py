from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from cryptography.fernet import Fernet


class TokenVault:
    def __init__(self, token_file: str, encryption_key: str) -> None:
        if not encryption_key:
            raise ValueError("TOKEN_ENCRYPTION_KEY is required for token encryption.")
        self._path = Path(token_file)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._fernet = Fernet(encryption_key.encode("utf-8"))

    def save_json(self, payload: dict[str, Any]) -> None:
        raw = json.dumps(payload).encode("utf-8")
        encrypted = self._fernet.encrypt(raw)
        self._path.write_bytes(encrypted)

    def load_json(self) -> dict[str, Any] | None:
        if not self._path.exists():
            return None
        encrypted = self._path.read_bytes()
        raw = self._fernet.decrypt(encrypted)
        return json.loads(raw.decode("utf-8"))

