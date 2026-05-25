from __future__ import annotations

import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ArchiveExport:
    source_dir: Path
    archive_path: Path
    file_count: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_dir": str(self.source_dir),
            "archive_path": str(self.archive_path),
            "file_count": self.file_count,
        }


def export_directory_zip(
    source_dir: str | Path,
    output_path: str | Path | None = None,
) -> ArchiveExport:
    source = Path(source_dir)
    if not source.exists():
        raise FileNotFoundError(f"Source directory not found: {source}")

    if not source.is_dir():
        raise NotADirectoryError(f"Source path is not a directory: {source}")

    target = Path(output_path) if output_path is not None else source.with_suffix(".zip")
    target.parent.mkdir(parents=True, exist_ok=True)

    files = sorted(path for path in source.rglob("*") if path.is_file())

    with zipfile.ZipFile(target, mode="w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, arcname=path.relative_to(source))

    return ArchiveExport(
        source_dir=source,
        archive_path=target,
        file_count=len(files),
    )


def list_archive_members(archive_path: str | Path) -> list[str]:
    path = Path(archive_path)
    if not path.exists():
        raise FileNotFoundError(f"Archive not found: {path}")

    with zipfile.ZipFile(path, mode="r") as archive:
        return sorted(archive.namelist())
