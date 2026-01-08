from __future__ import annotations

DEFAULT_IGNORE_DIRS = {
    ".git", ".hg", ".svn",
    "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache",
    "node_modules", "dist", "build", "out", "target",
    ".venv", "venv", "env", ".tox",
    ".idea", ".vscode",
}

DEFAULT_IGNORE_FILE_GLOBS = {
    "*.min.js", "*.min.css",
    "*.map",
    "*.lock",
}

DEFAULT_EXTS = {
    "py", "js", "ts", "tsx", "jsx",
    "cs", "java", "go", "rs", "php",
    "cpp", "cc", "c", "h", "hpp",
    "kt", "swift",
}

CONFIG_FILENAME = ".code-audit.json"
