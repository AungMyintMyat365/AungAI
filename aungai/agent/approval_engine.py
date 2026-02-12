from __future__ import annotations

from dataclasses import asdict
from typing import Any

from .models import ExecutionPlan, TaskContext
from ..database.repositories import ApprovalRepository, TaskRepository


class ApprovalEngine:
    def __init__(self, approvals: ApprovalRepository, tasks: TaskRepository) -> None:
        self._approvals = approvals
        self._tasks = tasks

    def enqueue(self, task: TaskContext, plan: ExecutionPlan) -> dict[str, Any]:
        destructive = any(a.destructive for a in plan.actions)
        confirmations_required = 2 if destructive else 1
        approval = {
            "task_id": task.id,
            "preview": plan.preview,
            "impact": plan.impact,
            "status": "pending",
            "confirmations_required": confirmations_required,
            "confirmations_received": 0,
        }
        self._tasks.update_status(task.id, "pending_approval")
        self._tasks.update_plan(task.id, self._plan_to_record(plan))
        return self._approvals.create(approval)

    def approve(self, task_id: str) -> dict[str, Any]:
        item = self._approvals.get_by_task_id(task_id)
        if not item:
            raise ValueError(f"No approval item found for task_id={task_id}")

        received = int(item.get("confirmations_received", 0)) + 1
        required = int(item.get("confirmations_required", 1))
        status = "approved" if received >= required else "pending"
        updated = self._approvals.update_by_task_id(
            task_id,
            {"confirmations_received": received, "status": status},
        )

        if status == "approved":
            self._tasks.update_status(task_id, "approved")
        return updated

    def cancel(self, task_id: str) -> dict[str, Any]:
        self._tasks.update_status(task_id, "cancelled")
        return self._approvals.update_by_task_id(task_id, {"status": "cancelled"})

    @staticmethod
    def _plan_to_record(plan: ExecutionPlan) -> dict[str, Any]:
        payload = asdict(plan)
        payload["task_type"] = plan.task_type.value
        return payload

