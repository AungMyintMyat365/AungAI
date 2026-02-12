from __future__ import annotations

from .models import ExecutionPlan, TaskType, ToolAction


class PlanBuilder:
    def build(self, task_type: TaskType, model_name: str, instruction: str) -> ExecutionPlan:
        actions: list[ToolAction] = []
        preview = "No external changes."
        impact = "Read-only request."
        requires_approval = False

        if task_type == TaskType.SYSTEM:
            actions.append(ToolAction(name="system_monitor", args={"mode": "snapshot"}))
        elif task_type == TaskType.GOOGLE_SHEETS_READ:
            actions.append(ToolAction(name="google_sheets_read", args={"instruction": instruction}))
        elif task_type == TaskType.GOOGLE_SHEETS_WRITE:
            actions.append(
                ToolAction(
                    name="google_sheets_write",
                    args={"instruction": instruction, "dry_run": True},
                    requires_approval=True,
                    external_write=True,
                )
            )
            preview = f"[Sheets Write Preview]\n{instruction}"
            impact = "Will modify Google Sheets data in specified range."
            requires_approval = True
        elif task_type in (TaskType.GOOGLE_DOCS_CREATE, TaskType.GOOGLE_DOCS_UPDATE):
            actions.append(
                ToolAction(
                    name="google_docs_write",
                    args={"instruction": instruction, "dry_run": True},
                    requires_approval=True,
                    external_write=True,
                )
            )
            preview = f"[Docs Write Preview]\n{instruction}"
            impact = "Will create or update Google Docs sections."
            requires_approval = True
        elif task_type == TaskType.FILE_WRITE:
            destructive = any(k in instruction.lower() for k in ["delete", "cleanup", "remove", "reset"])
            actions.append(
                ToolAction(
                    name="file_op",
                    args={"instruction": instruction, "dry_run": True},
                    requires_approval=True,
                    destructive=destructive,
                    external_write=True,
                )
            )
            preview = f"[File Change Preview]\n{instruction}"
            impact = "Will modify local files."
            requires_approval = True
        else:
            actions.append(ToolAction(name="llm_response", args={"instruction": instruction}))

        return ExecutionPlan(
            task_type=task_type,
            model_name=model_name,
            summary=f"Task classified as {task_type.value}",
            actions=actions,
            preview=preview,
            impact=impact,
            requires_approval=requires_approval,
        )

