from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Any, Dict, Set

from .presets import DEFAULT_EXTS, DEFAULT_IGNORE_DIRS, DEFAULT_IGNORE_FILE_GLOBS
from .config import load_config, merge_config
from .engine import RunOptions, run_audit
from .report_csv import write_csv
from .report_html import build_html_report
from .summarize import summarize_by_dir, print_top

def _split_csv(s: str) -> Set[str]:
    return {x.strip().lower().lstrip(".") for x in (s or "").split(",") if x.strip()}

def _split_csv_keep(s: str) -> Set[str]:
    return {x.strip() for x in (s or "").split(",") if x.strip()}

def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Recursive code audit: lines/functions/classes → CSV + HTML.")
    ap.add_argument("--root", default=".", help="專案根目錄（預設 .）")
    ap.add_argument("--out", default="", help="輸出檔名前綴（預設：<root>/.audit/report）")
    ap.add_argument("--ext", default="", help="掃描副檔名，逗號分隔（預設：常見語言）")
    ap.add_argument("--ignore-dirs", default="", help="忽略目錄，逗號分隔")
    ap.add_argument("--ignore-files", default="", help="忽略檔案 glob，逗號分隔")
    ap.add_argument("--dir-depth", type=int, default=0, help="資料夾彙總深度（預設 1）")
    ap.add_argument("--top", type=int, default=0, help="終端機 Top N（預設 12）")
    ap.add_argument("--no-config", action="store_true", help="不讀取 .code-audit.json")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()

    # 讀設定檔
    cfg: Dict[str, Any] = {}
    if not args.no_config:
        loaded = load_config(root)
        if loaded:
            cfg = loaded

    # 預設值（可被 cfg 覆蓋）
    defaults: Dict[str, Any] = {
        "ext": sorted(DEFAULT_EXTS),
        "ignore_dirs": sorted(DEFAULT_IGNORE_DIRS),
        "ignore_files": sorted(DEFAULT_IGNORE_FILE_GLOBS),
        "dir_depth": 1,
        "top": 12,
        "out": str((root / ".audit" / "report").resolve()),
    }

    merged = merge_config(defaults, cfg)

    # CLI 覆蓋
    if args.ext:
        merged["ext"] = [e.strip().lower().lstrip(".") for e in args.ext.split(",") if e.strip()]
    if args.ignore_dirs:
        merged["ignore_dirs"] = [d.strip() for d in args.ignore_dirs.split(",") if d.strip()]
    if args.ignore_files:
        merged["ignore_files"] = [g.strip() for g in args.ignore_files.split(",") if g.strip()]
    if args.dir_depth:
        merged["dir_depth"] = args.dir_depth
    if args.top:
        merged["top"] = args.top
    if args.out:
        merged["out"] = args.out

    exts = set(merged.get("ext") or [])
    ignore_dirs = set(merged.get("ignore_dirs") or [])
    ignore_files = set(merged.get("ignore_files") or [])
    dir_depth = int(merged.get("dir_depth") or 1)
    topn = int(merged.get("top") or 12)
    out_prefix = Path(str(merged.get("out") or "")).resolve()

    opt = RunOptions(
        root=root,
        out_prefix=out_prefix,
        exts=exts,
        ignore_dirs=ignore_dirs,
        ignore_files=ignore_files,
        dir_depth=dir_depth,
        top=topn,
    )

    metrics = run_audit(opt)
    if not metrics:
        print("找不到符合條件的檔案（可能副檔名或忽略規則設定不符）。")
        return

    # 輸出
    files_csv = Path(str(out_prefix) + "_files.csv")
    dirs_csv = Path(str(out_prefix) + "_dirs.csv")
    html_path = out_prefix.with_suffix(".html")

    file_rows = [m.to_row() for m in metrics]
    write_csv(files_csv, file_rows)

    dir_rows = summarize_by_dir(metrics, root, depth=max(1, dir_depth))
    write_csv(dirs_csv, dir_rows)

    build_html_report(metrics, html_path, title=f"Code Size Report @ {root.name}")

    print(f"\n掃描根目錄：{root}")
    print(f"檔案數量：{len(metrics)}")
    print(f"輸出：{files_csv}")
    print(f"輸出：{dirs_csv}")
    print(f"輸出：{html_path}")

    print_top(metrics, n=max(5, topn))

if __name__ == "__main__":
    main()
