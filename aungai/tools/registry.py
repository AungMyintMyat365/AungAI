from __future__ import annotations

from typing import Any

from ..config import AppSettings
from .file_tools import FileOperationTool
from .google_workspace import GoogleAuthManager, GoogleDocsTool, GoogleSheetsTool
from .system_monitor import SystemMonitorTool


class ToolRegistry:
    def __init__(self, settings: AppSettings) -> None:
        self._system = SystemMonitorTool()
        self._file = FileOperationTool()
        self._google_sheets: GoogleSheetsTool | None = None
        self._google_docs: GoogleDocsTool | None = None
        self._settings = settings

        if settings.token_encryption_key:
            auth = GoogleAuthManager(settings)
            self._google_sheets = GoogleSheetsTool(auth)
            self._google_docs = GoogleDocsTool(auth)

    def execute(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        if name == "system_monitor":
            return self._system.run(**args)

        if name == "file_op":
            return self._file.run(**args)

        if name == "google_sheets_read":
            if not self._google_sheets:
                raise RuntimeError("Google tools unavailable. Configure OAuth env vars.")
            args = {"operation": "read", **args}
            return self._google_sheets.run(**args)

        if name == "google_sheets_write":
            if not self._google_sheets:
                raise RuntimeError("Google tools unavailable. Configure OAuth env vars.")
            # Planner stores generic instruction for preview; operational payload should be supplied at runtime.
            operation = args.pop("operation", "update")
            return self._google_sheets.run(operation=operation, **args)

        if name == "google_docs_write":
            if not self._google_docs:
                raise RuntimeError("Google tools unavailable. Configure OAuth env vars.")
            operation = args.pop("operation", "update")
            return self._google_docs.run(operation=operation, **args)

        raise ValueError(f"Tool not registered: {name}")

