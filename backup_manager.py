
import shutil
from pathlib import Path
from typing import List, Optional
from config import BACKUP_FOLDER_PREFIX, DEFAULT_KEEP_COUNT
from logger_config import configure_logger
from utils import (
    get_backup_folder_name,
    get_timestamp,
    get_existing_backup_folders,
    get_log_file_path,
    is_file_modified,
    rotate_backups,
    ensure_directory,
    zip_folder,
)

class BackupManager:
  

    def __init__(
        self,
        source: Path,
        destination: Path,
        dry_run: bool = False,
        zip_backup: bool = False,
        keep: int = DEFAULT_KEEP_COUNT,
    ) -> None:
        self.source = source
        self.destination = destination
        self.dry_run = dry_run
        self.zip_backup = zip_backup
        self.keep = keep
        self.logger = configure_logger()
        self.copied_files: List[Path] = []
        self.skipped_files: List[Path] = []
        self.errors: List[str] = []
        self.deleted_backups: List[Path] = []
        self.zip_created: Optional[Path] = None
        self.backup_folder: Optional[Path] = None
        self.previous_backup_folder: Optional[Path] = None

    def run(self) -> None:
        try:
            self.logger.info("Backup started.")
            self.validate_paths()
            self.prepare_destination()
            self.previous_backup_folder = self.get_most_recent_backup_folder()
            self.create_backup_folder()
            self.sync_directory(self.source, self.backup_folder)

            if self.zip_backup and self.backup_folder is not None:
                self.create_zip_archive()

            if not self.dry_run:
                self.perform_rotation()

            self.log_summary()
            self.logger.info("Backup completed successfully.")
        except KeyboardInterrupt:
            message = "Backup interrupted by user."
            self.logger.error(message)
            self.errors.append(message)
            raise
        except Exception as exc:
            message = f"Backup failed: {exc}"
            self.logger.error(message)
            self.errors.append(message)
            raise

    def validate_paths(self) -> None:
        """Ensure source exists and destination can be created."""
        if not self.source.exists():
            raise FileNotFoundError(f"Source path does not exist: {self.source}")
        if not self.source.is_dir():
            raise NotADirectoryError(f"Source path is not a directory: {self.source}")

        if self.destination.exists() and not self.destination.is_dir():
            raise NotADirectoryError(f"Destination path is not a directory: {self.destination}")

        if self.keep < 0:
            raise ValueError("Keep count must be zero or greater.")

    def prepare_destination(self) -> None:
        """Create the destination directory if it does not exist."""
        ensure_directory(self.destination)

    def create_backup_folder(self) -> None:
        """Create a timestamped backup folder inside the destination."""
        timestamp = get_timestamp()
        self.backup_folder = self.destination / get_backup_folder_name(timestamp)
        if self.dry_run:
            self.logger.info("Dry run mode enabled; backup folder will not be created.")
        else:
            ensure_directory(self.backup_folder)
            self.logger.info(f"Created backup folder: {self.backup_folder}")

    def get_most_recent_backup_folder(self) -> Optional[Path]:
        """Return the most recent existing backup folder, if present."""
        existing_folders = get_existing_backup_folders(self.destination)
        if existing_folders:
            return existing_folders[0]
        return None

    def sync_directory(self, source_dir: Path, target_dir: Optional[Path]) -> None:
        """Recursively copy files from source to target using incremental logic."""
        if target_dir is None:
            return

        for item in source_dir.iterdir():
            target_item = target_dir / item.name
            if item.is_dir():
                if self.dry_run:
                    self.logger.info(f"Would create directory: {target_item}")
                else:
                    ensure_directory(target_item)
                self.sync_directory(item, target_item)
            elif item.is_file():
                self.sync_file(item, target_item)

    def sync_file(self, source_file: Path, destination_file: Path) -> None:
        """Copy a file when it is new or modified compared to the latest previous backup."""
        reference_file = None
        if self.previous_backup_folder is not None:
            reference_file = self.previous_backup_folder / source_file.relative_to(self.source)

        try:
            if is_file_modified(source_file, reference_file):
                if self.dry_run:
                    self.logger.info(f"Would copy: {source_file.relative_to(self.source)}")
                else:
                    destination_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source_file, destination_file)
                    self.logger.info(f"Copied: {source_file.relative_to(self.source)}")
                self.copied_files.append(source_file.relative_to(self.source))
            else:
                self.logger.info(f"Skipped: {source_file.relative_to(self.source)}")
                self.skipped_files.append(source_file.relative_to(self.source))
        except PermissionError as exc:
            message = f"Permission denied: {source_file} -> {exc}"
            self.logger.error(message)
            self.errors.append(message)
        except OSError as exc:
            message = f"File copy error: {source_file} -> {exc}"
            self.logger.error(message)
            self.errors.append(message)

    def create_zip_archive(self) -> None:
        """Compress the new backup folder into a ZIP archive."""
        if self.backup_folder is None:
            return

        zip_path = self.destination / f"{self.backup_folder.name}.zip"
        if self.dry_run:
            self.logger.info(f"Would create ZIP archive: {zip_path}")
            return

        try:
            zip_folder(self.backup_folder, zip_path)
            self.zip_created = zip_path
            self.logger.info(f"ZIP created: {zip_path}")
        except Exception as exc:
            message = f"ZIP creation failed: {exc}"
            self.logger.error(message)
            self.errors.append(message)

    def perform_rotation(self) -> None:
        """Delete older backups beyond the configured keep count."""
        try:
            self.deleted_backups = rotate_backups(self.destination, self.keep)
            for folder in self.deleted_backups:
                self.logger.info(f"Deleted old backup: {folder}")
        except Exception as exc:
            message = f"Backup rotation failed: {exc}"
            self.logger.error(message)
            self.errors.append(message)

    def log_summary(self) -> None:
        """Log a summary of the backup session."""
        self.logger.info(f"Total copied files: {len(self.copied_files)}")
        self.logger.info(f"Total skipped files: {len(self.skipped_files)}")
        if self.deleted_backups:
            self.logger.info(f"Total deleted backups: {len(self.deleted_backups)}")
        if self.zip_created is not None:
            self.logger.info(f"ZIP archive path: {self.zip_created}")
        if self.errors:
            self.logger.error(f"Total errors: {len(self.errors)}")
        self.logger.info(f"Log file: {get_log_file_path()}")
