#!/usr/bin/env python3
"""Safely restore the MAQAM DAW Knowledge ZIP into a source directory."""
from __future__ import annotations

import argparse
from pathlib import Path, PurePosixPath, PureWindowsPath
import stat
import zipfile


REPO_ROOT = Path(__file__).resolve().parents[1]


def safe_member_target(root: Path, member: zipfile.ZipInfo) -> Path:
    """Return a contained extraction target or reject unsafe ZIP members."""
    name = member.filename
    windows_name = PureWindowsPath(name)
    portable_name = PurePosixPath(name.replace("\\", "/"))

    if not name or "\x00" in name:
        raise ValueError(f"Invalid archive path: {name!r}")
    if windows_name.is_absolute() or windows_name.drive:
        raise ValueError(f"Absolute or drive-qualified archive path: {name}")
    if portable_name.is_absolute() or ".." in portable_name.parts:
        raise ValueError(f"Unsafe archive path: {name}")
    if stat.S_ISLNK(member.external_attr >> 16):
        raise ValueError(f"Symbolic links are not allowed in source archives: {name}")

    target = (root / Path(*portable_name.parts)).resolve()
    resolved_root = root.resolve()
    if target != resolved_root and resolved_root not in target.parents:
        raise ValueError(f"Archive path escapes extraction directory: {name}")
    return target


def restore_archive(archive_path: Path, output_dir: Path) -> int:
    if not archive_path.is_file():
        raise FileNotFoundError(f"Archive not found: {archive_path}")
    output_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(archive_path) as archive:
        bad_member = archive.testzip()
        if bad_member is not None:
            raise ValueError(f"Corrupt ZIP member: {bad_member}")
        for member in archive.infolist():
            safe_member_target(output_dir, member)
        archive.extractall(output_dir)
        return len(archive.infolist())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "archive",
        type=Path,
        help="Path to the original maqam-daw-knowledge ZIP archive",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO_ROOT / "knowledge/source/extracted",
        help="Extraction directory (default: knowledge/source/extracted)",
    )
    args = parser.parse_args()

    try:
        count = restore_archive(args.archive, args.output)
    except (OSError, zipfile.BadZipFile, ValueError) as exc:
        raise SystemExit(str(exc)) from exc

    print(f"Restored {count} archive entries to {args.output}")


if __name__ == "__main__":
    main()
