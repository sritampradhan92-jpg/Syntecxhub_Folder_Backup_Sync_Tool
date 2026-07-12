
from pathlib import Path
TIMESTAMP_FORMAT: str = "%Y-%m-%d_%H-%M-%S"

BACKUP_FOLDER_PREFIX: str = "backup_"
DEFAULT_KEEP_COUNT: int = 5
LOG_DIR_NAME: str = "logs"
LOG_FILE_NAME: str = "backup.log"
COPY_FUNCTION: str = "copy2"
DEFAULT_SOURCE_DIR: Path = Path("source")
DEFAULT_DESTINATION_DIR: Path = Path("backups")
GITIGNORE_ENTRIES = [
    "venv/",
    "__pycache__/",
    "*.pyc",
    "logs/*.log",
]
