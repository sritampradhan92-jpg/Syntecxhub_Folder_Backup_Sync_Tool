
import argparse
import sys
from pathlib import Path
from backup_manager import BackupManager
from config import DEFAULT_DESTINATION_DIR, DEFAULT_SOURCE_DIR
def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Folder Backup / Sync Tool with incremental backups, ZIP support, and rotation."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE_DIR,
        help="Source directory to back up. Default is 'source'.",
    )
    parser.add_argument(
        "--destination",
        type=Path,
        default=DEFAULT_DESTINATION_DIR,
        help="Destination directory for backups. Default is 'backups'.",
    )
    parser.add_argument(
        "--zip",
        action="store_true",
        help="Create a ZIP archive of the backup folder.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would happen without copying any files.",
    )
    parser.add_argument(
        "--keep",
        type=int,
        default=5,
        help="Number of backup folders to keep when rotating backups. Default is 5.",
    )
    return parser.parse_args()


def display_header(source: Path, destination: Path) -> None:
    """Display a friendly CLI header with source and destination info."""
    separator = "=" * 37
    print(separator)
    print("Folder Backup Tool")
    print(separator)
    print(f"Source:      {source}")
    print(f"Destination: {destination}")
    print(separator)


def main() -> int:
    """Main entry point for the backup CLI application."""
    try:
        args = parse_arguments()
        display_header(args.source, args.destination)

        backup_manager = BackupManager(
            source=args.source,
            destination=args.destination,
            dry_run=args.dry_run,
            zip_backup=args.zip,
            keep=args.keep,
        )
        backup_manager.run()

        if args.dry_run:
            print("Dry run completed. No files were copied.")
        else:
            print("Backup completed successfully.")
            if args.zip:
                print(f"ZIP Created: {backup_manager.zip_created}")
            if backup_manager.deleted_backups:
                print(f"Deleted {len(backup_manager.deleted_backups)} old backup(s).")

        return 0
    except FileNotFoundError as exc:
        print(f"Error: {exc}")
        return 1
    except NotADirectoryError as exc:
        print(f"Error: {exc}")
        return 1
    except ValueError as exc:
        print(f"Error: {exc}")
        return 1
    except KeyboardInterrupt:
        print("Backup interrupted by user.")
        return 2
    except Exception as exc:
        print(f"Unexpected error: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
