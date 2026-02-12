from __future__ import annotations

import logging

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from ..agent import AgentOrchestrator
from .formatters import to_telegram_text

logger = logging.getLogger(__name__)


class TelegramInterface:
    def __init__(self, token: str, orchestrator: AgentOrchestrator) -> None:
        self._app = Application.builder().token(token).build()
        self._orchestrator = orchestrator
        self._register_handlers()

    def _register_handlers(self) -> None:
        self._app.add_handler(CommandHandler("task", self._task))
        self._app.add_handler(CommandHandler("approve", self._approve))
        self._app.add_handler(CommandHandler("cancel", self._cancel))
        self._app.add_handler(CommandHandler("status", self._status))
        self._app.add_handler(CommandHandler("model", self._model))
        self._app.add_handler(CommandHandler("logs", self._logs))
        self._app.add_error_handler(self._on_error)

    async def _task(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        instruction = " ".join(context.args).strip()
        if not instruction:
            await update.message.reply_text("Usage: /task <instruction>")
            return
        user_id = str(update.effective_user.id)
        result = self._orchestrator.submit_task(user_id=user_id, instruction=instruction, source="telegram")
        await update.message.reply_text(to_telegram_text(result, view="task"))

    async def _approve(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        user_id = str(update.effective_user.id)
        task_id = context.args[0] if context.args else None
        result = self._orchestrator.approve_task(task_id=task_id, user_id=user_id)
        await update.message.reply_text(to_telegram_text(result, view="approve"))

    async def _cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        user_id = str(update.effective_user.id)
        task_id = context.args[0] if context.args else None
        result = self._orchestrator.cancel_task(task_id=task_id, user_id=user_id)
        await update.message.reply_text(to_telegram_text(result, view="cancel"))

    async def _status(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await update.message.reply_text(to_telegram_text(self._orchestrator.status(), view="status"))

    async def _model(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not context.args:
            await update.message.reply_text("Usage: /model <openai|ollama|claude>")
            return
        user_id = str(update.effective_user.id)
        result = self._orchestrator.set_model(user_id=user_id, model_name=context.args[0])
        await update.message.reply_text(to_telegram_text(result))

    async def _logs(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await update.message.reply_text(to_telegram_text(self._orchestrator.get_logs(limit=20), view="logs"))

    async def _on_error(self, update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
        logger.exception("Unhandled telegram error", exc_info=context.error)
        if isinstance(update, Update) and update.effective_message:
            await update.effective_message.reply_text(f"Request failed: {context.error}")

    def run_polling(self) -> None:
        self._app.run_polling()
