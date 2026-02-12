from __future__ import annotations

import sys

from .bootstrap import build_orchestrator
from .config import get_settings
from .config.logging_config import setup_logging
from .interfaces.cli import run_cli
from .interfaces.telegram_bot import TelegramInterface


def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level, quiet_http_logs=settings.quiet_http_logs)
    orchestrator = build_orchestrator(settings)

    if len(sys.argv) > 1 and sys.argv[1] == "telegram":
        # Remove transport mode token so downstream CLI parser remains unchanged.
        sys.argv.pop(1)
        if not settings.telegram_bot_token:
            raise RuntimeError("TELEGRAM_BOT_TOKEN is required to run telegram mode.")
        TelegramInterface(settings.telegram_bot_token, orchestrator).run_polling()
        return

    run_cli(orchestrator)


if __name__ == "__main__":
    main()
