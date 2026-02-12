from __future__ import annotations

import json
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.table import Table


def _short(value: Any, limit: int = 80) -> str:
    text = str(value)
    return text if len(text) <= limit else f"{text[: limit - 3]}..."


def print_cli(payload: Any, view: str = "default") -> None:
    console = Console()
    if not isinstance(payload, dict):
        console.print(Panel(json.dumps(payload, indent=2, default=str), title="Result"))
        return

    if view == "status":
        _print_status_cli(console, payload)
        return
    if view == "logs":
        _print_logs_cli(console, payload)
        return
    if view in {"task", "approve", "cancel"}:
        _print_task_cli(console, payload)
        return

    console.print(Panel(json.dumps(payload, indent=2, default=str), title="Result"))


def _print_status_cli(console: Console, payload: dict[str, Any]) -> None:
    llm = payload.get("llm", {})
    summary = Table(show_header=False, box=None)
    summary.add_row("Safe Mode", str(payload.get("safe_mode")))
    summary.add_row("Default Model", str(llm.get("default_model", "-")))
    summary.add_row("Available Models", ", ".join(llm.get("available_models", [])) or "-")
    summary.add_row("Pending Approvals", str(len(payload.get("pending_approvals", []))))
    summary.add_row("Recent Tasks", str(len(payload.get("latest_tasks", []))))
    console.print(Panel(summary, title="AungAI Status", border_style="cyan"))

    tasks = payload.get("latest_tasks", [])
    if tasks:
        table = Table(title="Latest Tasks", border_style="blue")
        table.add_column("Task ID")
        table.add_column("Status")
        table.add_column("Type")
        table.add_column("Instruction")
        for item in tasks:
            plan = item.get("plan", {}) if isinstance(item.get("plan"), dict) else {}
            table.add_row(
                _short(item.get("id", "-"), 12),
                str(item.get("status", "-")),
                str(plan.get("task_type", "-")),
                _short(item.get("instruction", "-"), 50),
            )
        console.print(table)


def _print_logs_cli(console: Console, payload: dict[str, Any] | list[dict[str, Any]]) -> None:
    logs = payload if isinstance(payload, list) else [payload]
    table = Table(title="Recent Logs", border_style="magenta")
    table.add_column("Time")
    table.add_column("Level")
    table.add_column("Task")
    table.add_column("Message")
    for row in logs:
        table.add_row(
            _short(row.get("created_at", "-"), 19),
            str(row.get("level", "-")),
            _short(row.get("task_id", "-"), 12),
            _short(row.get("message", "-"), 70),
        )
    console.print(table)


def _print_task_cli(console: Console, payload: dict[str, Any]) -> None:
    box = Table(show_header=False, box=None)
    box.add_row("Task ID", str(payload.get("task_id", "-")))
    box.add_row("Status", str(payload.get("status", "-")))
    if payload.get("message"):
        box.add_row("Message", _short(payload["message"], 100))
    console.print(Panel(box, title="Task Result", border_style="green"))

    if payload.get("preview"):
        console.print(Panel(str(payload["preview"]), title="Preview", border_style="yellow"))
    if payload.get("impact"):
        console.print(Panel(str(payload["impact"]), title="Impact", border_style="yellow"))

    results = payload.get("results", [])
    if results:
        table = Table(title="Execution Results", border_style="green")
        table.add_column("Tool")
        table.add_column("Output")
        for item in results:
            table.add_row(str(item.get("tool", "-")), _short(json.dumps(item.get("output", {}), default=str), 110))
        console.print(table)


def to_telegram_text(payload: Any, view: str = "default") -> str:
    if not isinstance(payload, dict):
        return json.dumps(payload, indent=2, default=str)

    if view == "status":
        llm = payload.get("llm", {})
        lines = [
            "AungAI Status",
            f"Safe Mode: {payload.get('safe_mode')}",
            f"Default Model: {llm.get('default_model', '-')}",
            f"Available Models: {', '.join(llm.get('available_models', [])) or '-'}",
            f"Pending Approvals: {len(payload.get('pending_approvals', []))}",
            f"Recent Tasks: {len(payload.get('latest_tasks', []))}",
        ]
        return "\n".join(lines)

    if view in {"task", "approve", "cancel"}:
        lines = [
            "Task Result",
            f"Task ID: {payload.get('task_id', '-')}",
            f"Status: {payload.get('status', '-')}",
        ]
        if payload.get("message"):
            lines.append(f"Message: {_short(payload.get('message'), 120)}")
        if payload.get("preview"):
            lines.append(f"Preview: {_short(payload.get('preview'), 120)}")
        if payload.get("impact"):
            lines.append(f"Impact: {_short(payload.get('impact'), 120)}")

        results = payload.get("results", [])
        if results:
            lines.append("Results:")
            for item in results:
                lines.append(f"- {item.get('tool', '-')}: {_short(item.get('output'), 120)}")
        return "\n".join(lines)

    if view == "logs":
        logs = payload if isinstance(payload, list) else [payload]
        lines = ["Recent Logs"]
        for row in logs[:10]:
            lines.append(
                f"- [{row.get('level', '-')}] {_short(row.get('task_id', '-'), 8)} "
                f"{_short(row.get('message', '-'), 60)}"
            )
        return "\n".join(lines)

    return json.dumps(payload, indent=2, default=str)

