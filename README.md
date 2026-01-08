# code-audit-toolkit

一個「零額外套件」的程式碼體檢工具：遞迴掃描專案，統計每個檔案的行數 / 有效程式行 / 註解行 / 空白行 / 函式數 / 類別數，並輸出：

- `*_files.csv`：逐檔明細
- `*_dirs.csv`：依資料夾彙總
- `*.html`：可離線開啟的互動泡泡散點圖（滑過看細節）
- 終端機 Top 排行榜：快速找出肥大熱點

支援：
- Python：AST 計數（較準：function/class/method/async）
- 其他語言：regex 估算（抓熱點與排序很好用）
  - js/ts/tsx/jsx、cs、java、go、rs、c/cpp/h 等

---

## 安裝

### 方式 A：在工具專案內安裝（推薦）
```bash
pip install -e .
```

安裝後會有兩個指令：
- `code-audit`（CLI）
- `code-audit-ui`（UI，Tkinter）

> Windows 若系統沒有 Tkinter，UI 可能無法啟動；CLI 不受影響。

### 方式 B：不安裝也能用（攜帶式）
```bash
python -m code_audit.cli --root <你的專案>
```

---

## 快速開始（CLI）

在「要掃描的專案根目錄」執行：

```bash
code-audit --root . --out .audit/report --ext py
```

常見 Windows 範例（排除複製檔、輸出到 .audit）：

```bat
code-audit --root . --out .audit\report --ext py ^
  --ignore-dirs ".git,__pycache__,node_modules,dist,build,.venv,venv,target,.idea,.vscode" ^
  --ignore-files "* - 複製*.py,*.min.js,*.map,*.lock"
```

完成後會產生：
- `.audit/report_files.csv`
- `.audit/report_dirs.csv`
- `.audit/report.html`

---

## 使用設定檔（每個專案一份）

在專案根目錄放 `.code-audit.json`，之後只要：

```bash
code-audit --root .
```

範例：

```json
{
  "ext": ["py","js","ts"],
  "ignore_dirs": [".git","__pycache__","node_modules",".venv","dist","build"],
  "ignore_files": ["* - 複製*.py","*.min.js","*.map","*.lock"],
  "dir_depth": 2,
  "top": 15,
  "out": ".audit/report"
}
```

CLI 參數會覆蓋設定檔中的同名欄位。

若要完全忽略設定檔：
```bash
code-audit --root . --no-config
```

---

## UI（Tkinter）

在任何專案根目錄執行：

```bash
code-audit-ui
```

或：

```bash
python -m code_audit.ui_tk
```

UI 支援選擇根目錄、設定副檔名/忽略規則、並一鍵開啟輸出 HTML/CSV。

---

## 小技巧：怎麼找「最該先重構」的檔案？

- 先看 `report.html` 右上角（函式多 + 有效行多）
- 再看 `lines_per_function` 高的檔案（巨型函式密度偏高）
- 再看 `report_dirs.csv` 找最胖資料夾（模組切分方向）

---

## License
MIT
