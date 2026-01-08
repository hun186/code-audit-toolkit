from __future__ import annotations

import os
import sys
import threading
import subprocess
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import webbrowser
from pathlib import Path

from .presets import DEFAULT_IGNORE_DIRS, DEFAULT_IGNORE_FILE_GLOBS, DEFAULT_EXTS

def _default_out(root: Path) -> str:
    return str((root / ".audit" / "report").resolve())

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("code-audit-toolkit — 行數/函式數統計")
        self.geometry("980x620")

        cwd = Path.cwd().resolve()

        self.root_dir = tk.StringVar(value=str(cwd))
        self.out_prefix = tk.StringVar(value=_default_out(cwd))
        self.exts = tk.StringVar(value=",".join(sorted(DEFAULT_EXTS)))
        self.ignore_dirs = tk.StringVar(value=",".join(sorted(DEFAULT_IGNORE_DIRS)))
        self.ignore_files = tk.StringVar(value=",".join(sorted(DEFAULT_IGNORE_FILE_GLOBS)))
        self.dir_depth = tk.StringVar(value="1")
        self.topn = tk.StringVar(value="12")

        self._build_ui()

    def _build_ui(self):
        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        def row(label, var, btn_text=None, btn_cmd=None):
            r = ttk.Frame(frm)
            r.pack(fill="x", pady=4)
            ttk.Label(r, text=label, width=16).pack(side="left")
            e = ttk.Entry(r, textvariable=var)
            e.pack(side="left", fill="x", expand=True)
            if btn_text and btn_cmd:
                ttk.Button(r, text=btn_text, command=btn_cmd).pack(side="left", padx=6)

        row("專案根目錄", self.root_dir, "選擇…", self.pick_root)
        row("輸出前綴", self.out_prefix, "選擇…", self.pick_out_prefix)
        row("副檔名 ext", self.exts)
        row("忽略目錄", self.ignore_dirs)
        row("忽略檔案", self.ignore_files)

        r = ttk.Frame(frm)
        r.pack(fill="x", pady=6)
        ttk.Label(r, text="彙總深度", width=16).pack(side="left")
        ttk.Entry(r, textvariable=self.dir_depth, width=8).pack(side="left")
        ttk.Label(r, text="Top N", padding=(16,0,0,0)).pack(side="left")
        ttk.Entry(r, textvariable=self.topn, width=8).pack(side="left")

        btns = ttk.Frame(frm)
        btns.pack(fill="x", pady=10)

        self.run_btn = ttk.Button(btns, text="執行掃描", command=self.run_audit)
        self.run_btn.pack(side="left")

        ttk.Button(btns, text="開啟 HTML", command=self.open_html).pack(side="left", padx=6)
        ttk.Button(btns, text="開啟 files.csv", command=lambda: self.open_file("_files.csv")).pack(side="left", padx=6)
        ttk.Button(btns, text="開啟 dirs.csv", command=lambda: self.open_file("_dirs.csv")).pack(side="left", padx=6)

        ttk.Separator(frm).pack(fill="x", pady=8)

        self.log = tk.Text(frm, height=22, wrap="word")
        self.log.pack(fill="both", expand=True)
        self.log.insert("end", f"使用的 Python：{sys.executable}\n\n")

    def pick_root(self):
        d = filedialog.askdirectory(title="選擇專案根目錄")
        if d:
            self.root_dir.set(d)
            self.out_prefix.set(_default_out(Path(d).resolve()))

    def pick_out_prefix(self):
        d = filedialog.askdirectory(title="選擇輸出資料夾（建議 .audit）")
        if not d:
            return
        prefix = str((Path(d) / "report").resolve())
        self.out_prefix.set(prefix)

    def append_log(self, s: str):
        self.log.insert("end", s)
        self.log.see("end")

    def run_audit(self):
        root = self.root_dir.get().strip()
        out_prefix = self.out_prefix.get().strip()
        exts = self.exts.get().strip()
        ignore_dirs = self.ignore_dirs.get().strip()
        ignore_files = self.ignore_files.get().strip()
        dir_depth = self.dir_depth.get().strip() or "1"
        topn = self.topn.get().strip() or "12"

        Path(out_prefix).parent.mkdir(parents=True, exist_ok=True)

        cmd = [
            sys.executable, "-m", "code_audit.cli",
            "--root", root,
            "--out", out_prefix,
            "--ext", exts,
            "--ignore-dirs", ignore_dirs,
            "--ignore-files", ignore_files,
            "--dir-depth", dir_depth,
            "--top", topn,
            "--no-config",
        ]

        self.run_btn.config(state="disabled")
        self.append_log("\n=== 開始執行 ===\n")
        self.append_log(" ".join(cmd) + "\n\n")

        def worker():
            try:
                p = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    cwd=root,
                )
                for line in p.stdout:
                    self.after(0, self.append_log, line)
                rc = p.wait()
                self.after(0, self.append_log, f"\n=== 完成，exit code={rc} ===\n")
            except Exception as e:
                self.after(0, self.append_log, f"\n[ERROR] {e}\n")
            finally:
                self.after(0, lambda: self.run_btn.config(state="normal"))

        threading.Thread(target=worker, daemon=True).start()

    def report_base(self) -> Path:
        return Path(self.out_prefix.get().strip()).resolve()

    def open_html(self):
        p = self.report_base().with_suffix(".html")
        if not p.exists():
            messagebox.showwarning("尚未產生報告", f"找不到：{p}\n請先執行掃描。")
            return
        webbrowser.open(p.as_uri())

    def open_file(self, suffix: str):
        base = self.report_base()
        p = Path(str(base) + suffix)
        if not p.exists():
            messagebox.showwarning("尚未產生報告", f"找不到：{p}\n請先執行掃描。")
            return
        try:
            os.startfile(str(p))  # Windows
        except Exception:
            webbrowser.open(p.as_uri())

def main() -> None:
    try:
        App().mainloop()
    except tk.TclError as e:
        print("UI 無法啟動（可能缺少 Tkinter）。你仍可使用 CLI：code-audit")
        print(e)

if __name__ == "__main__":
    main()
