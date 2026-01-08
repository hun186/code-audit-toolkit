from __future__ import annotations

import html as _html
import math
from datetime import datetime
from pathlib import Path
from typing import List

from .metrics import FileMetrics

def build_html_report(metrics: List[FileMetrics], out_html: Path, title: str) -> None:
    """
    生成自包含 HTML（不用外部 CDN）：
    - SVG 泡泡散點圖：x=functions, y=code_lines, r=log(bytes)
    - 滑過顯示 tooltip
    """
    out_html.parent.mkdir(parents=True, exist_ok=True)

    xs = [m.functions for m in metrics]
    ys = [m.code_lines for m in metrics]
    x_max = max(xs) if xs else 1
    y_max = max(ys) if ys else 1

    W, H = 1100, 700
    pad = 60

    def sx(x: float) -> float:
        return pad + (x / (x_max or 1)) * (W - 2 * pad)

    def sy(y: float) -> float:
        return H - pad - (y / (y_max or 1)) * (H - 2 * pad)

    def sr(b: float) -> float:
        b = max(1.0, float(b))
        return 4 + math.log(b, 10) * 3

    points = []
    for m in metrics:
        tooltip = (
            f"{m.path}\n"
            f"code_lines={m.code_lines}, functions={m.functions}, classes={m.classes}\n"
            f"lines/func={m.lines_per_function:.1f}, bytes={m.bytes}"
        )
        points.append({
            "cx": sx(m.functions),
            "cy": sy(m.code_lines),
            "r": max(3.0, min(28.0, sr(m.bytes))),
            "tooltip": tooltip,
        })

    def ticks(maxv: int, n: int):
        if maxv <= 0:
            return [0] * (n + 1)
        step = max(1, int(maxv / n))
        return [i * step for i in range(n + 1)]

    xt = ticks(x_max, 5)
    yt = ticks(y_max, 5)

    svg_parts = []
    svg_parts.append(f'<line x1="{pad}" y1="{H-pad}" x2="{W-pad}" y2="{H-pad}" stroke="#999" />')
    svg_parts.append(f'<line x1="{pad}" y1="{pad}" x2="{pad}" y2="{H-pad}" stroke="#999" />')

    for v in xt:
        x = sx(v)
        svg_parts.append(f'<line x1="{x}" y1="{H-pad}" x2="{x}" y2="{H-pad+6}" stroke="#999" />')
        svg_parts.append(f'<text x="{x}" y="{H-pad+22}" font-size="12" text-anchor="middle" fill="#333">{v}</text>')

    for v in yt:
        y = sy(v)
        svg_parts.append(f'<line x1="{pad-6}" y1="{y}" x2="{pad}" y2="{y}" stroke="#999" />')
        svg_parts.append(f'<text x="{pad-10}" y="{y+4}" font-size="12" text-anchor="end" fill="#333">{v}</text>')

    svg_parts.append(f'<text x="{(W)/2}" y="{H-15}" font-size="14" text-anchor="middle" fill="#111">functions（函式數）</text>')
    svg_parts.append(f'<text x="18" y="{H/2}" font-size="14" text-anchor="middle" fill="#111" transform="rotate(-90 18 {H/2})">code_lines（有效程式行）</text>')

    for p in points:
        tip = _html.escape(p["tooltip"])
        svg_parts.append(
            f'<circle class="pt" data-tip="{tip}" cx="{p["cx"]:.2f}" cy="{p["cy"]:.2f}" r="{p["r"]:.2f}" '
            f'fill="#4C78A8" fill-opacity="0.35" stroke="#4C78A8" stroke-opacity="0.6" />'
        )

    svg = "\n".join(svg_parts)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    html_text = f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>{_html.escape(title)}</title>
<style>
  body {{ font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans TC", Arial; margin: 18px; color: #111; }}
  .meta {{ color:#555; font-size: 13px; margin-bottom: 10px; }}  .tip {{
    position: fixed; left: 0; top: 0;
    background: rgba(20,20,20,0.92); color: #fff; padding: 10px 12px;
    border-radius: 10px; font-size: 12px; line-height: 1.35;
    white-space: pre-wrap; word-break: break-word;
    display: none; z-index: 9999;
    max-width: min(56vw, 560px);
    max-height: 55vh;
    overflow: auto;
    pointer-events: none;
  }}
  .legend {{ font-size: 13px; color:#444; margin: 8px 0 14px; }}
  .box {{ border: 1px solid #e5e5e5; border-radius: 14px; padding: 14px; }}
  svg {{ width: 100%; height: auto; }}
</style>
</head>
<body>
<h2 style="margin:0 0 6px;">{_html.escape(title)}</h2>
<div class="meta">產生時間：{now}　｜　點大小約等於 log(bytes)　｜　滑過泡泡看檔案資訊</div>
<div class="legend">建議先看右上角（函式多、程式行也多）與「Y 很高但 X 很低」（巨型檔 / 巨型函式密度偏高）。</div>

<div class="box">
  <svg viewBox="0 0 {W} {H}" role="img" aria-label="bubble scatter">
    {svg}
  </svg>
</div>

<div id="tip" class="tip"></div>

<script>
  const tip = document.getElementById('tip');
  function showTip(e, text) {{
    tip.textContent = text;
    tip.style.display = 'block';

    const offset = 12;
    // 先把位置歸零，確保量測正確
    tip.style.left = '0px';
    tip.style.top  = '0px';

    // 量測 tooltip 尺寸
    const rect = tip.getBoundingClientRect();
    const vw = window.innerWidth || document.documentElement.clientWidth;
    const vh = window.innerHeight || document.documentElement.clientHeight;

    let x = e.clientX + offset;
    let y = e.clientY + offset;

    // 右/下邊界：避免跑出畫面
    x = Math.min(x, vw - rect.width  - offset);
    y = Math.min(y, vh - rect.height - offset);

    // 左/上邊界：避免負值
    x = Math.max(offset, x);
    y = Math.max(offset, y);

    tip.style.left = x + 'px';
    tip.style.top  = y + 'px';
  }}
  function hideTip() {{ tip.style.display = 'none'; }}
  document.querySelectorAll('.pt').forEach(el => {{
    el.addEventListener('mousemove', (e) => showTip(e, el.dataset.tip || ''));
    el.addEventListener('mouseleave', hideTip);
  }});
</script>
</body>
</html>
"""
    out_html.write_text(html_text, encoding="utf-8")
