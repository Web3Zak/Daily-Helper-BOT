import logging
from pathlib import Path
from datetime import datetime

_logger: logging.Logger | None = None


def setup_logger():
    global _logger
    if _logger:
        return _logger

    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    log_file = logs_dir / f"run_{datetime.now():%Y%m%d_%H%M%S}.log"

    logger = logging.getLogger("automation_hub")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    formatter = logging.Formatter(
        "[%(asctime)s][%(project)s][%(account)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # file
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)

    # console
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    _logger = logger
    return logger


def log(project: str, account: str, message: str):
    logger = setup_logger()
    logger.info(
        message,
        extra={
            "project": project,
            "account": account
        }
    )
