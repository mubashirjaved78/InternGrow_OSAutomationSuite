"""
Cortex - File Sorter Module
Handles categorizing files by type, a safe dry-run preview mode, and
compressing log files into a zip archive (upgrade feature).
"""

import os
import shutil
import zipfile
from pathlib import Path
from datetime import datetime

# Extension -> category folder name
CATEGORY_MAP = {
    # Images
    ".jpg": "Images", ".jpeg": "Images", ".png": "Images", ".gif": "Images",
    ".bmp": "Images", ".svg": "Images", ".webp": "Images", ".ico": "Images",
    # Documents
    ".pdf": "Documents", ".doc": "Documents", ".docx": "Documents",
    ".txt": "Documents", ".xls": "Documents", ".xlsx": "Documents",
    ".ppt": "Documents", ".pptx": "Documents", ".csv": "Documents",
    # Videos
    ".mp4": "Videos", ".mkv": "Videos", ".avi": "Videos", ".mov": "Videos",
    ".wmv": "Videos", ".flv": "Videos",
    # Audio
    ".mp3": "Audio", ".wav": "Audio", ".flac": "Audio", ".aac": "Audio",
    ".m4a": "Audio",
    # Archives
    ".zip": "Archives", ".rar": "Archives", ".7z": "Archives", ".tar": "Archives",
    ".gz": "Archives",
    # Code
    ".py": "Code", ".js": "Code", ".html": "Code", ".css": "Code",
    ".java": "Code", ".cpp": "Code", ".c": "Code", ".json": "Code",
    # Logs (handled specially — also gets zipped)
    ".log": "Logs",
}

DEFAULT_CATEGORY = "Others"


def _get_category(file_path: Path) -> str:
    ext = file_path.suffix.lower()
    return CATEGORY_MAP.get(ext, DEFAULT_CATEGORY)


def scan_directory(directory: str) -> dict:
    """
    Dry-run preview — scans the directory and returns a plan of what
    WOULD happen, without moving or deleting anything.

    Returns: {
        "category_name": [list of filenames],
        ...
    }
    """
    directory_path = Path(directory)
    plan = {}

    if not directory_path.exists() or not directory_path.is_dir():
        return plan

    for item in directory_path.iterdir():
        if item.is_file():
            category = _get_category(item)
            plan.setdefault(category, []).append(item.name)

    return plan


def sort_files(directory: str, progress_callback=None) -> dict:
    """
    Actually moves files into category subfolders.

    progress_callback(current, total, message) is called after each file,
    used to update a GUI progress bar.

    Returns a summary: {"moved": [...], "errors": [...]}
    """
    directory_path = Path(directory)
    summary = {"moved": [], "errors": []}

    if not directory_path.exists() or not directory_path.is_dir():
        summary["errors"].append(f"Directory not found: {directory}")
        return summary

    files = [f for f in directory_path.iterdir() if f.is_file()]
    total = len(files)

    for index, file_path in enumerate(files, start=1):
        try:
            category = _get_category(file_path)
            category_folder = directory_path / category
            category_folder.mkdir(exist_ok=True)

            destination = category_folder / file_path.name
            # Avoid overwriting an existing file with the same name
            if destination.exists():
                stem, suffix = file_path.stem, file_path.suffix
                counter = 1
                while destination.exists():
                    destination = category_folder / f"{stem}_{counter}{suffix}"
                    counter += 1

            shutil.move(str(file_path), str(destination))
            summary["moved"].append((file_path.name, category))

            if progress_callback:
                progress_callback(index, total, f"Moved {file_path.name} → {category}/")

        except Exception as e:
            summary["errors"].append(f"{file_path.name}: {e}")
            if progress_callback:
                progress_callback(index, total, f"Error moving {file_path.name}")

    return summary


def compress_logs(directory: str, progress_callback=None) -> dict:
    """
    Finds all .log files inside the directory's "Logs" subfolder (created
    by sort_files) — or directly in the given directory if sorting hasn't
    happened yet — compresses them into a single timestamped zip archive,
    then removes the original .log files.

    This is the internship's specific "upgrade feature" requirement.

    Returns: {"archive": path_or_None, "compressed_files": [...], "errors": [...]}
    """
    directory_path = Path(directory)
    result = {"archive": None, "compressed_files": [], "errors": []}

    # Prefer the Logs subfolder if it exists (post-sort), else scan the root
    logs_folder = directory_path / "Logs"
    search_folder = logs_folder if logs_folder.exists() else directory_path

    log_files = list(search_folder.glob("*.log"))

    if not log_files:
        result["errors"].append("No .log files found to compress.")
        return result

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_path = search_folder / f"Logs_Archive_{timestamp}.zip"

    try:
        with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            total = len(log_files)
            for index, log_file in enumerate(log_files, start=1):
                zipf.write(log_file, arcname=log_file.name)
                result["compressed_files"].append(log_file.name)
                if progress_callback:
                    progress_callback(index, total, f"Compressing {log_file.name}")

        # Remove originals only after a successful zip write
        for log_file in log_files:
            log_file.unlink()

        result["archive"] = str(archive_path)

    except Exception as e:
        result["errors"].append(str(e))

    return result
