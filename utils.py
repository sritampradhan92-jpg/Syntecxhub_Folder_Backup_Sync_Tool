
import os
import shutil
import zipfile
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from config import BACKUP_FOLDER_PREFIX, DEFAULT_KEEP_COUNT, DEFAULT_DESTINATION_DIR, DEFAULT_SOURCE_DIR, LOG_DIR_NAME, LOG_FILE_NAME, TIMESTAMP_FORMAT


def ensure_directory(path: Path) -> None:
    """Ensure the specified directory exists."""
    path.mkdir(parents=True, exist_ok=True)


def get_timestamp() -> str:
    return datetime.now().strftime(TIMESTAMP_FORMAT)


def get_backup_folder_name(timestamp: str) -> str:
  
    return f"{BACKUP_FOLDER_PREFIX}{timestamp}"


def is_file_modified(source_file: Path, reference_file: Optional[Path]) -> bool:
    if reference_file is None or not reference_file.exists():
        return True

    try:
        source_stat = source_file.stat()
        ref_stat = reference_file.stat()
    except OSError:
        return True

    if source_stat.st_size != ref_stat.st_size:
        return True

    if source_stat.st_mtime > ref_stat.st_mtime:
        return True

    return False


def zip_folder(source_folder: Path, zip_path: Path) -> None:
    with zipfile.ZipFile(zip_path, mode="w", compression=zipfile.ZIP_DEFLATED) as archive:
        for root, _, files in os.walk(source_folder):
            for filename in files:
                file_path = Path(root) / filename
                archive_path = file_path.relative_to(source_folder.parent)
                archive.write(file_path, arcname=archive_path)


def get_existing_backup_folders(destination: Path) -> List[Path]:
    backup_folders = [
        item for item in destination.iterdir()
        if item.is_dir() and item.name.startswith(BACKUP_FOLDER_PREFIX)
    ]
    return sorted(backup_folders, key=lambda folder: folder.stat().st_mtime, reverse=True)


def rotate_backups(destination: Path, keep_count: int = DEFAULT_KEEP_COUNT) -> List[Path]:
    deleted_backups: List[Path] = []
    backup_folders = get_existing_backup_folders(destination)

    for folder in backup_folders[keep_count:]:
        try:
            shutil.rmtree(folder)
            deleted_backups.append(folder)
        except OSError:
            continue

    return deleted_backups


def get_log_file_path() -> Path:
    return Path(LOG_DIR_NAME) / LOG_FILE_NAME


def get_default_source() -> Path:
    return DEFAULT_SOURCE_DIR


def get_default_destination() -> Path:
    return DEFAULT_DESTINATION_DIR
