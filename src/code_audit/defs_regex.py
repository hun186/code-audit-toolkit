from __future__ import annotations

import re
from typing import Tuple

_RE_GO_FUNC = re.compile(r"^\s*func\s+(?:\([^)]+\)\s*)?([A-Za-z_]\w*)\s*\(", re.MULTILINE)
_RE_RS_FN = re.compile(r"^\s*(?:pub\s+)?(?:async\s+)?fn\s+([A-Za-z_]\w*)\s*\(", re.MULTILINE)

_RE_CSHARP_METHOD = re.compile(
    r"^\s*(?:\[.*\]\s*)*(?:(?:public|private|protected|internal|static|virtual|override|sealed|new|async)\s+)*"
    r"(?:[\w<>\[\],\s]+\s+)+([A-Za-z_]\w*)\s*\([^;]*\)\s*(?:\{|=>)",
    re.MULTILINE
)
_RE_JAVA_METHOD = re.compile(
    r"^\s*(?:(?:public|private|protected|static|final|abstract|synchronized|native|strictfp)\s+)*"
    r"(?:[\w<>\[\],\s]+\s+)+([A-Za-z_]\w*)\s*\([^;]*\)\s*\{",
    re.MULTILINE
)

_RE_CLASS_COMMON = re.compile(r"^\s*(?:export\s+)?class\s+([A-Za-z_]\w*)", re.MULTILINE)
_RE_CSHARP_CLASS = re.compile(r"^\s*(?:public|private|protected|internal)?\s*(?:sealed\s+|abstract\s+)?class\s+([A-Za-z_]\w*)", re.MULTILINE)

_RE_JS_FUNCTION_DECL = re.compile(r"^\s*function\s+([A-Za-z_]\w*)\s*\(", re.MULTILINE)
_RE_JS_ARROW_ASSIGN = re.compile(r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_]\w*)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>", re.MULTILINE)
_RE_JS_ARROW_ASSIGN2 = re.compile(r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_]\w*)\s*=\s*(?:async\s*)?[A-Za-z_]\w*\s*=>", re.MULTILINE)

_CONTROL_NAMES = {"if", "for", "while", "switch", "catch", "using", "lock", "foreach", "return", "new"}

def count_defs_by_regex(text: str, ext: str) -> Tuple[int, int]:
    """
    回傳：functions, classes（估算）
    """
    functions = 0
    classes = 0

    if ext == "go":
        functions = len(_RE_GO_FUNC.findall(text))
    elif ext == "rs":
        functions = len(_RE_RS_FN.findall(text))
    elif ext == "cs":
        classes = len(_RE_CSHARP_CLASS.findall(text))
        names = _RE_CSHARP_METHOD.findall(text)
        functions = sum(1 for n in names if n not in _CONTROL_NAMES)
    elif ext == "java":
        classes = len(re.findall(r"^\s*(?:public\s+)?class\s+([A-Za-z_]\w*)", text, re.MULTILINE))
        names = _RE_JAVA_METHOD.findall(text)
        functions = sum(1 for n in names if n not in _CONTROL_NAMES)
    elif ext in {"js","ts","jsx","tsx"}:
        classes = len(_RE_CLASS_COMMON.findall(text))
        functions = (
            len(_RE_JS_FUNCTION_DECL.findall(text))
            + len(_RE_JS_ARROW_ASSIGN.findall(text))
            + len(_RE_JS_ARROW_ASSIGN2.findall(text))
        )
    else:
        classes = len(_RE_CLASS_COMMON.findall(text))
        functions = 0

    return functions, classes
