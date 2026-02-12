from __future__ import annotations

import logging
from dataclasses import asdict
from typing import Any

from ..config import AppSettings
from ..database.repositories import ApprovalRepository, LogRepository, SettingsRepository, TaskRepository
from ..llm import LLMRouter
from ..memory import MemoryService
from ..tools import ToolRegistry
from .approval_engine import ApprovalEngine
from .models import ExecutionPlan, TaskContext, TaskType, ToolAction
from .parser import CommandParser
from .planner import PlanBuilder

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    def __init__(
        self,
        settings: AppSettings,
        tasks: TaskRepository,
        approvals: ApprovalRepository,
        logs: LogRepository,
        memory: MemoryService,
        user_settings: SettingsRepository,
        llm_router: LLMRouter,
        tools: ToolRegistry,
    ) -> None:
        self._settings = settings
        self._tasks = tasks
        self._approvals = approvals
        self._logs = logs
        self._memory = memory
        self._user_settings = user_settings
        self._parser = CommandParser()
        self._planner = PlanBuilder()
        self._approval_engine = ApprovalEngine(approvals, tasks)
        self._llm = llm_router
        self._tools = tools

    def submit_task(self, user_id: str, instruction: str, source: str = "cli") -> dict[str, Any]:
        task = TaskContext(user_id=user_id, instruction=instruction, source=source)
        self._tasks.create(
            {
                "id": task.id,
                "user_id": task.user_id,
                "instruction": task.instruction,
                "source": source,
                "status": task.status.value,
                "metadata": task.metadata,
            }
        )
        self._logs.write(task.id, "INFO", "Task received", {"instruction": instruction, "source": source})

        task_type = self._parser.classify(instruction)
        model_override = self._parser.extract_model_override(instruction) or self._get_user_model(user_id)
        model_name = self._llm.select_model(task_type=task_type, override=model_override)

        plan = self._planner.build(task_type=task_type, model_name=model_name, instruction=instruction)
        self._tasks.update_plan(task.id, self._plan_to_record(plan))

        if plan.requires_approval:
            approval_item = self._approval_engine.enqueue(task, plan)
            self._logs.write(task.id, "INFO", "Task queued for approval", approval_item)
            return {
                "task_id": task.id,
                "status": "pending_approval",
                "summary": plan.summary,
                "preview": plan.preview,
                "impact": plan.impact,
                "approval": approval_item,
            }

        return self._execute(task.id, plan)

    def approve_task(self, task_id: str | None = None, user_id: str | None = None) -> dict[str, Any]:
        target_task_id = task_id or self._resolve_latest_pending_task_id(user_id=user_id)
        if not target_task_id:
            scope = f" for user {user_id}" if user_id else ""
            raise ValueError(f"No pending approvals found{scope}.")

        if not task_id:
            self._logs.write(target_task_id, "INFO", "Auto-selected latest pending approval", {"user_id": user_id})

        approval = self._approval_engine.approve(target_task_id)
        self._logs.write(target_task_id, "INFO", "Approval received", approval)

        if approval.get("status") != "approved":
            return {
                "task_id": target_task_id,
                "status": "pending_approval",
                "message": f"Confirmation {approval.get('confirmations_received')}/{approval.get('confirmations_required')}",
            }

        stored = self._tasks.get(target_task_id)
        if not stored:
            raise ValueError(f"Task not found: {target_task_id}")
        plan_record = stored.get("plan")
        if not plan_record:
            raise ValueError(f"Task has no plan: {target_task_id}")

        plan = self._plan_from_record(plan_record)
        for action in plan.actions:
            action.args["dry_run"] = False
        return self._execute(target_task_id, plan)

    def cancel_task(self, task_id: str | None = None, user_id: str | None = None) -> dict[str, Any]:
        target_task_id = task_id or self._resolve_latest_pending_task_id(user_id=user_id)
        if not target_task_id:
            scope = f" for user {user_id}" if user_id else ""
            raise ValueError(f"No pending approvals found{scope}.")

        approval = self._approval_engine.cancel(target_task_id)
        self._logs.write(target_task_id, "WARNING", "Task cancelled", approval)
        return {"task_id": target_task_id, "status": "cancelled", "approval": approval}

    def set_model(self, user_id: str, model_name: str) -> dict[str, Any]:
        if model_name not in ("openai", "ollama", "claude"):
            raise ValueError("Model must be one of: openai, ollama, claude")
        payload = self._user_settings.set(user_id, "model_override", model_name)
        return {"user_id": user_id, "model": model_name, "record": payload}

    def status(self) -> dict[str, Any]:
        pending = self._approvals.pending(limit=50)
        latest_tasks = self._tasks.latest(limit=10)
        return {
            "safe_mode": self._settings.safe_mode,
            "llm": self._llm.health(),
            "pending_approvals": pending,
            "latest_tasks": latest_tasks,
        }

    def get_logs(self, limit: int = 20) -> list[dict[str, Any]]:
        return self._logs.latest(limit=limit)

    def _execute(self, task_id: str, plan: ExecutionPlan) -> dict[str, Any]:
        self._tasks.update_status(task_id, "executing")
        self._logs.write(task_id, "INFO", "Execution started", {"model": plan.model_name, "task_type": plan.task_type.value})

        results: list[dict[str, Any]] = []
        for action in plan.actions:
            try:
                if action.name == "llm_response":
                    prompt = action.args["instruction"]
                    result = {
                        "tool": "llm",
                        "model": plan.model_name,
                        "output": self._llm.generate(plan.model_name, prompt, system="You are AungAI OS Agent."),
                    }
                else:
                    result = {"tool": action.name, "output": self._tools.execute(action.name, action.args)}

                results.append(result)
                self._logs.write(task_id, "INFO", "Action executed", {"action": action.name, "result": result})
            except Exception as exc:
                self._tasks.update_status(task_id, "failed")
                self._logs.write(task_id, "ERROR", "Execution failed", {"action": action.name, "error": str(exc)})
                return {
                    "task_id": task_id,
                    "status": "failed",
                    "failed_action": action.name,
                    "error": str(exc),
                    "results": results,
                }

        self._tasks.update_status(task_id, "completed")
        self._logs.write(task_id, "INFO", "Execution completed")
        return {"task_id": task_id, "status": "completed", "results": results}

    def _get_user_model(self, user_id: str) -> str | None:
        item = self._user_settings.get(user_id, "model_override")
        return str(item.get("value")) if item else None

    def _resolve_latest_pending_task_id(self, user_id: str | None = None) -> str | None:
        for approval in self._approvals.pending(limit=100):
            task_id = approval.get("task_id")
            if not task_id:
                continue
            if not user_id:
                return str(task_id)
            task = self._tasks.get(str(task_id))
            if task and str(task.get("user_id")) == str(user_id):
                return str(task_id)
        return None

    @staticmethod
    def _plan_to_record(plan: ExecutionPlan) -> dict[str, Any]:
        payload = asdict(plan)
        payload["task_type"] = plan.task_type.value
        return payload

    @staticmethod
    def _plan_from_record(record: dict[str, Any]) -> ExecutionPlan:
        actions = [ToolAction(**a) for a in record.get("actions", [])]
        return ExecutionPlan(
            task_type=TaskType(record.get("task_type", "unknown")),
            model_name=record.get("model_name", "openai"),
            summary=record.get("summary", ""),
            actions=actions,
            preview=record.get("preview", ""),
            impact=record.get("impact", ""),
            requires_approval=bool(record.get("requires_approval", False)),
        )
