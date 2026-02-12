from __future__ import annotations

import re

from .models import TaskType


class CommandParser:
    def classify(self, instruction: str) -> TaskType:
        text = instruction.lower().strip()

        if any(k in text for k in ["cpu", "ram", "disk", "system status", "performance"]):
            return TaskType.SYSTEM
        if any(k in text for k in ["code", "refactor", "python", "node", "react", "next.js", "flutter"]):
            return TaskType.CODING
        if "analy" in text or "reason" in text or "compare" in text:
            return TaskType.REASONING
        if any(k in text for k in ["sheet read", "read sheet", "sheets read"]):
            return TaskType.GOOGLE_SHEETS_READ
        if any(k in text for k in ["sheet update", "sheet append", "write sheet", "sheets write"]):
            return TaskType.GOOGLE_SHEETS_WRITE
        if any(k in text for k in ["docs create", "create doc", "new document"]):
            return TaskType.GOOGLE_DOCS_CREATE
        if any(k in text for k in ["docs update", "update doc", "edit doc"]):
            return TaskType.GOOGLE_DOCS_UPDATE
        if any(
            k in text
            for k in [
                "write file",
                "modify file",
                "rename file",
                "delete file",
                "cleanup",
                "create folder",
                "create directory",
                "mkdir",
            ]
        ):
            return TaskType.FILE_WRITE
        return TaskType.UNKNOWN

    def extract_model_override(self, instruction: str) -> str | None:
        match = re.search(r"(?:^|\s)/model\s+(ollama|openai|claude)\b", instruction.lower())
        return match.group(1) if match else None
