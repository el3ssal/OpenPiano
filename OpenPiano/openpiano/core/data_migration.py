"""One-time, non-destructive migration of the app-data folder.

Ahmed asked (17 Dec 2026) for the default data folder to be
``%LOCALAPPDATA%\\OpenPiano`` instead of ``OpenPianoEl3ssal``. Existing
users keep everything: on first run, files from the old folder
(settings, added soundfonts and their sidecars, sheet drafts) are
copied into the new folder. Nothing is overwritten and the old folder
is left untouched, so no data can be lost by migrating.
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

from openpiano.core.config import DATA_DIR_NAME, LEGACY_DATA_DIR_NAME

_MIGRATION_DONE = False


def migrate_legacy_data_dir(local_app_data: str | Path | None = None) -> int:
    """Copy missing files from the legacy data folder; return count copied.

    Idempotent and safe to call on every startup: existing files in the
    new folder always win, and any failure leaves the old folder as the
    untouched source of truth for the next attempt.
    """
    global _MIGRATION_DONE
    if local_app_data is None:
        if _MIGRATION_DONE:
            return 0
        local_app_data = os.environ.get("LOCALAPPDATA")
        if not local_app_data:
            return 0
    base = Path(local_app_data)
    old_dir = base / LEGACY_DATA_DIR_NAME
    new_dir = base / DATA_DIR_NAME
    if old_dir == new_dir or not old_dir.is_dir():
        _MIGRATION_DONE = True
        return 0
    copied = 0
    try:
        for source in old_dir.rglob("*"):
            if source.is_symlink() or not source.is_file():
                continue
            target = new_dir / source.relative_to(old_dir)
            if target.exists():
                continue
            try:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
                copied += 1
            except OSError:
                continue
    except OSError:
        return copied
    _MIGRATION_DONE = True
    return copied
