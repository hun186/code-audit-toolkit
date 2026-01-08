from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List

from .metrics import FileMetrics

def summarize_by_dir(metrics: List[FileMetrics], root: Path, depth: int = 1) -> List[Dict]:
    """
    depth=1：以 root 下第一層資料夾彙總；檔案直接在 root 下則歸類為 "."
    """
    out: Dict[str, Dict] = {}
    for m in metrics:
        p = Path(m.path)
        try:
            rel = p.relative_to(root)
        except Exception:
            rel = p

        parts = rel.parts
        key = parts[0] if len(parts) > 1 else "."
        if depth > 1 and len(parts) > depth:
            key = "/".join(parts[:depth])

        d = out.setdefault(key, {
            "dir": key,
            "files": 0,
            "code_lines": 0,
            "total_lines": 0,
            "functions": 0,
            "classes": 0,
            "bytes": 0,
        })
        d["files"] += 1
        d["code_lines"] += m.code_lines
        d["total_lines"] += m.total_lines
        d["functions"] += m.functions
        d["classes"] += m.classes
        d["bytes"] += m.bytes

    rows = list(out.values())
    rows.sort(key=lambda r: (r["code_lines"], r["functions"], r["bytes"]), reverse=True)
    for r in rows:
        r["lines_per_function"] = (r["code_lines"] / r["functions"]) if r["functions"] else float("inf")
    return rows

def print_top(metrics: List[FileMetrics], n: int = 12) -> None:
    def pbar(title: str):
        print("\n" + title)
        print("-" * len(title))

    pbar(f"Top {n}：有效程式行最多（最胖檔案）")
    for m in sorted(metrics, key=lambda x: x.code_lines, reverse=True)[:n]:
        lpf = m.lines_per_function
        lpf_s = "∞" if math.isinf(lpf) else f"{lpf:.1f}"
        print(f"{m.code_lines:6d} lines | fn={m.functions:4d} | cls={m.classes:3d} | l/f={lpf_s:>6} | {m.path}")

    pbar(f"Top {n}：函式數最多")
    for m in sorted(metrics, key=lambda x: x.functions, reverse=True)[:n]:
        lpf = m.lines_per_function
        lpf_s = "∞" if math.isinf(lpf) else f"{lpf:.1f}"
        print(f"fn={m.functions:4d} | lines={m.code_lines:6d} | l/f={lpf_s:>6} | {m.path}")

    pbar(f"Top {n}：平均每函式有效行數最高（疑似巨型函式 / 腳本化）")
    cand = [m for m in metrics if m.code_lines >= 80]
    cand.sort(key=lambda x: x.lines_per_function, reverse=True)
    for m in cand[:n]:
        lpf = m.lines_per_function
        lpf_s = "∞" if math.isinf(lpf) else f"{lpf:.1f}"
        print(f"l/f={lpf_s:>6} | lines={m.code_lines:6d} | fn={m.functions:4d} | {m.path}")
