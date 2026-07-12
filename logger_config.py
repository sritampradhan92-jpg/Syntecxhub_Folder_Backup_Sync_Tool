
import logging
from logging import Logger
from pathlib import Path
from config import LOG_DIR_NAME, LOG_FILE_NAME

def configure_logger() -> Logger:
    
    log_directory = Path(LOG_DIR_NAME)
    log_directory.mkdir(parents=True, exist_ok=True)

    log_file_path = log_directory / LOG_FILE_NAME
    log_file_path.touch(exist_ok=True)

    logger = logging.getLogger("folder_backup_sync_tool")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        file_handler = logging.FileHandler(log_file_path, encoding="utf-8")
        file_formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    return logger
