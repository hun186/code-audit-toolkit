from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional

from .presets import CONFIG_FILENAME

def load_config(root: Path) -> Optional[Dict[str, Any]]:
    """
    從 root/.code-audit.json 讀取設定；不存在則回傳 None。
    """
    p = root / CONFIG_FILENAME
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        # 設定檔壞掉時，不讓整個工具崩潰
        return None

def merge_config(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """
    淺層合併：override 覆蓋 base。
    """
    out = dict(base or {})
    for k, v in (override or {}).items():
        if v is None:
            continue
        out[k] = v
    return out
