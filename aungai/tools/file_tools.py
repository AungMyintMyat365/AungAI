from __future__ import annotations

from pathlib import Path
from typing import Any

from .base import Tool


class FileOperationTool(Tool):
    name = "file_op"

    def run(self, **kwargs: Any) -> dict[str, Any]:
        instruction = str(kwargs.get("instruction", ""))
        dry_run = bool(kwargs.get("dry_run", True))

        # Intentional conservative behavior. Execution is explicit and limited.
        if dry_run:
            return {
                "mode": "dry-run",
                "preview": instruction,
                "impact": "No file changes applied.",
            }

        lowered = instruction.lower()
        if lowered.startswith("write file "):
            parts = instruction.split("::", maxsplit=1)
            if len(parts) != 2:
                raise ValueError("Expected format: write file <path>::<content>")
            path_part = parts[0].replace("write file", "", 1).strip()
            content = parts[1]
            path = Path(path_part)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            return {"status": "written", "path": str(path)}

        if lowered.startswith("rename file "):
            # Format: rename file old_path -> new_path
            payload = instruction.replace("rename file", "", 1).strip()
            old, new = [p.strip() for p in payload.split("->", maxsplit=1)]
            old_p = Path(old)
            new_p = Path(new)
            old_p.rename(new_p)
            return {"status": "renamed", "from": old, "to": new}

        if lowered.startswith("delete file "):
            payload = instruction.replace("delete file", "", 1).strip()
            path = Path(payload)
            path.unlink(missing_ok=False)
            return {"status": "deleted", "path": str(path)}

        if lowered.startswith("create folder ") or lowered.startswith("create directory ") or lowered.startswith("mkdir "):
            payload = instruction
            if lowered.startswith("create folder "):
                payload = instruction.replace("create folder", "", 1).strip()
            elif lowered.startswith("create directory "):
                payload = instruction.replace("create directory", "", 1).strip()
            else:
                payload = instruction.replace("mkdir", "", 1).strip()

            path = Path(payload)
            path.mkdir(parents=True, exist_ok=True)
            return {"status": "folder_created", "path": str(path)}

        raise ValueError("Unsupported file operation instruction.")
