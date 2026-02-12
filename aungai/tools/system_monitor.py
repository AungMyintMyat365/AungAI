from __future__ import annotations

from typing import Any

import psutil

from .base import Tool


class SystemMonitorTool(Tool):
    name = "system_monitor"

    def run(self, **kwargs: Any) -> dict[str, Any]:
        cpu = psutil.cpu_percent(interval=1)
        ram = psutil.virtual_memory()
        root_path = psutil.disk_partitions()[0].mountpoint if psutil.disk_partitions() else "/"
        disk = psutil.disk_usage(root_path)

        suggestions = []
        if cpu > 85:
            suggestions.append("High CPU detected: review background processes and startup apps.")
        if ram.percent > 85:
            suggestions.append("High memory usage: close heavy apps and inspect leaks.")
        if disk.percent > 90:
            suggestions.append("Low disk space: remove stale artifacts after review (dry-run first).")
        if not suggestions:
            suggestions.append("System metrics are within normal bounds.")

        return {
            "cpu_percent": cpu,
            "ram_percent": ram.percent,
            "disk_percent": disk.percent,
            "suggestions": suggestions,
            "dry_run_supported": True,
        }
