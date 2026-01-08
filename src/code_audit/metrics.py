from __future__ import annotations

from dataclasses import dataclass, asdict
import math
from typing import Dict, Tuple

@dataclass
class FileMetrics:
    path: str
    ext: str
    bytes: int
    mtime_iso: str

    total_lines: int
    code_lines: int
    comment_lines: int
    blank_lines: int

    functions: int
    classes: int

    py_top_level_functions: int = 0
    py_methods: int = 0
    py_async_functions: int = 0

    @property
    def lines_per_function(self) -> float:
        if self.functions <= 0:
            return float("inf") if self.code_lines > 0 else 0.0
        return self.code_lines / self.functions

    def to_row(self) -> Dict:
        d = asdict(self)
        lpf = self.lines_per_function
        d["lines_per_function"] = float("inf") if math.isinf(lpf) else round(lpf, 2)
        return d


def count_lines_generic(text: str, ext: str) -> Tuple[int, int, int, int]:
    """
    回傳：total, code, comment, blank
    - comment：以單行註解為主；多行註解做簡化估計（夠抓熱點）
    """
    lines = text.splitlines()
    total = len(lines)
    blank = 0
    comment = 0
    code = 0

    # 單行註解
    if ext == "py":
        line_comment_prefixes = ["#"]
    elif ext in {"js","ts","jsx","tsx","java","cs","go","rs","cpp","cc","c","h","hpp","kt","swift","php"}:
        line_comment_prefixes = ["//", "#"]
    else:
        line_comment_prefixes = ["#","//"]

    # 多行註解（簡化）
    block_comment_open = block_comment_close = None
    if ext in {"js","ts","jsx","tsx","java","cs","go","rs","cpp","cc","c","h","hpp","kt","swift","php"}:
        block_comment_open, block_comment_close = "/*", "*/"

    in_block = False

    for raw in lines:
        s = raw.strip()
        if not s:
            blank += 1
            continue

        if block_comment_open and block_comment_close:
            if in_block:
                comment += 1
                if block_comment_close in s:
                    in_block = False
                continue
            else:
                if s.startswith(block_comment_open):
                    comment += 1
                    if block_comment_close not in s:
                        in_block = True
                    continue

        if any(s.startswith(p) for p in line_comment_prefixes):
            comment += 1
            continue

        code += 1

    return total, code, comment, blank
