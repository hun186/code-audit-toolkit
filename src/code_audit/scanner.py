from __future__ import annotations

import fnmatch
import os
from pathlib import Path
from typing import Iterable, Set

def should_ignore_dir(dir_name: str, ignore_dirs: Set[str]) -> bool:
    return dir_name in ignore_dirs

def should_ignore_file(path: Path, ignore_file_globs: Set[str]) -> bool:
    name = path.name
    return any(fnmatch.fnmatch(name, g) for g in ignore_file_globs)

def iter_source_files(root: Path, exts: Set[str], ignore_dirs: Set[str], ignore_file_globs: Set[str]) -> Iterable[Path]:
    """
    遞迴走訪 root，回傳符合副檔名且未被忽略的檔案 Path。
    """
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not should_ignore_dir(d, ignore_dirs)]
        for fn in filenames:
            p = Path(dirpath) / fn
            if should_ignore_file(p, ignore_file_globs):
                continue
            ext = p.suffix.lower().lstrip(".")
            if ext in exts:
                yield p

def safe_read_text(p: Path) -> str | None:
    """
    盡量用可用編碼讀檔；讀不到就回 None。
    """
    try:
        data = p.read_bytes()
    except Exception:
        return None
    for enc in ("utf-8", "utf-8-sig", "cp950", "big5", "latin1"):
        try:
            return data.decode(enc)
        except Exception:
            continue
    return None
