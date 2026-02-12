from __future__ import annotations

from .agent import AgentOrchestrator
from .config import AppSettings, get_settings
from .database import SupabaseService
from .database.repositories import (
    ApprovalRepository,
    LogRepository,
    MemoryRepository,
    SettingsRepository,
    TaskRepository,
)
from .llm import LLMRouter
from .memory import MemoryService
from .tools import ToolRegistry


def build_orchestrator(settings: AppSettings | None = None) -> AgentOrchestrator:
    cfg = settings or get_settings()
    db = SupabaseService(cfg)
    if not db.enabled:
        raise RuntimeError("Supabase is required. Configure SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY.")

    task_repo = TaskRepository(db)
    approval_repo = ApprovalRepository(db)
    log_repo = LogRepository(db)
    memory_repo = MemoryRepository(db)
    settings_repo = SettingsRepository(db)

    memory_service = MemoryService(memory_repo)
    llm_router = LLMRouter(cfg)
    tools = ToolRegistry(cfg)

    return AgentOrchestrator(
        settings=cfg,
        tasks=task_repo,
        approvals=approval_repo,
        logs=log_repo,
        memory=memory_service,
        user_settings=settings_repo,
        llm_router=llm_router,
        tools=tools,
    )

