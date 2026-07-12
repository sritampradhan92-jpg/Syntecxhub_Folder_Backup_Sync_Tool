# Folder Backup / Sync Tool

## Project Overview

Folder Backup / Sync Tool is a professional Python CLI application that copies files and folders from a source directory to a destination directory. It provides timestamped backups, incremental file synchronization, dry-run mode, ZIP compression, backup rotation, logging, and robust error handling using only Python standard library modules.

## Features

- Timestamped incremental backups
- Preserves folder structure, metadata, and timestamps using `shutil.copy2()`
- Dry-run mode to preview operations without copying files
- Optional ZIP compression for each backup
- Backup rotation with `--keep` option to retain the newest backups
- Detailed logging to `logs/backup.log`
- Meaningful CLI output and graceful error handling

## Folder Structure

```
Folder_Backup_Sync_Tool/
├── backup.py
├── backup_manager.py
├── logger_config.py
├── utils.py
├── config.py
├── README.md
├── requirements.txt
├── .gitignore
├── source/
├── backups/
└── logs/
    └── backup.log
```

## Installation

No external dependencies are required. This project uses only Python standard library modules.

1. Ensure Python 3.11+ is installed.
2. Clone or download the repository.
3. Run the backup tool from the repository root.

## Usage

Basic backup:

```bash
python backup.py --source source --destination backups
```

Create a timestamped backup and compress it:

```bash
python backup.py --source source --destination backups --zip
```

Dry-run mode to preview actions:

```bash
python backup.py --source source --destination backups --dry-run
```

Keep only the newest 5 backups:

```bash
python backup.py --source source --destination backups --keep 5
```

## CLI Examples

- Copy from the default `source` folder to `backups`:
  `python backup.py`
- Preview without writing files:
  `python backup.py --dry-run`
- Create a ZIP archive of the new backup:
  `python backup.py --zip`
- Rotate backups and keep the latest 3 folders:
  `python backup.py --keep 3`

## Screenshots Placeholder

Add screenshots of the tool running here once available.

## Future Improvements

- Add support for exclude patterns and file filters
- Add a configuration file for reusable backup profiles
- Add email or webhook notifications for completed backups
- Add performance optimizations for extremely large directories

## License

This project is provided under an open source license. Use as needed for learning, internship projects, and professional practice.

## Author

Folder Backup / Sync Tool developed as a Python CLI project demonstrating standard library usage, clean architecture, and practical backup workflows.
