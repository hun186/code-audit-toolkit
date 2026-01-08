from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Set

from .scanner import iter_source_files, safe_read_text
from .metrics import FileMetrics, count_lines_generic
from .defs_py import count_defs_python
from .defs_regex import count_defs_by_regex

@dataclass
class RunOptions:
    root: Path
    out_prefix: Path
    exts: Set[str]
    ignore_dirs: Set[str]
    ignore_files: Set[str]
    dir_depth: int = 1
    top: int = 12

def run_audit(opt: RunOptions) -> List[FileMetrics]:
    metrics: List[FileMetrics] = []
    root = opt.root

    for p in iter_source_files(root, opt.exts, opt.ignore_dirs, opt.ignore_files):
        text = safe_read_text(p)
        if text is None:
            continue

        ext = p.suffix.lower().lstrip(".")
        st = p.stat()
        mtime_iso = datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds")

        total, code, comment, blank = count_lines_generic(text, ext)

        if ext == "py":
            fn, cls, top_fn, methods, async_fn = count_defs_python(text)
            fm = FileMetrics(
                path=str(p),
                ext=ext,
                bytes=st.st_size,
                mtime_iso=mtime_iso,
                total_lines=total,
                code_lines=code,
                comment_lines=comment,
                blank_lines=blank,
                functions=fn,
                classes=cls,
                py_top_level_functions=top_fn,
                py_methods=methods,
                py_async_functions=async_fn,
            )
        else:
            fn, cls = count_defs_by_regex(text, ext)
            fm = FileMetrics(
                path=str(p),
                ext=ext,
                bytes=st.st_size,
                mtime_iso=mtime_iso,
                total_lines=total,
                code_lines=code,
                comment_lines=comment,
                blank_lines=blank,
                functions=fn,
                classes=cls,
            )

        metrics.append(fm)

    return metrics
