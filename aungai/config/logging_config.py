import logging


NOISY_LOGGERS = (
    "httpx",
    "httpcore",
    "postgrest",
    "supabase",
    "realtime",
    "gotrue",
)


def setup_logging(level: str = "INFO", quiet_http_logs: bool = True) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    if quiet_http_logs:
        for logger_name in NOISY_LOGGERS:
            logging.getLogger(logger_name).setLevel(logging.WARNING)
