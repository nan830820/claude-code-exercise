# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 專案說明

以 Python CLI 為核心的會議全週期管理工具。從建立會議、管理議程、記錄筆記、追蹤待辦事項，到匯入逐字稿（支援 speaker 解析）、匯出繁體中文 PDF 報告，一條指令完成。

**技術棧：** Typer（CLI）、Rich（顯示）、SQLAlchemy 2.0（ORM）、SQLite、Pydantic v2、fpdf2（PDF）

---

## 常用指令

```bash
# 安裝依賴
pip install -r requirements.txt

# 執行（資料庫首次執行時自動建立）
python main.py --help
python main.py meeting list

# 執行測試
pytest
pytest tests/test_meeting_service.py          # 單一測試檔
pytest tests/test_meeting_service.py::test_fn # 單一測試函式
```

Windows 下 UTF-8 輸出已在 `main.py` 處理，無需額外設定。

---

## 架構

四層嚴格分離，每層只能往下呼叫：

```
cli/ → services/ → models/ (ORM)
          ↓
       utils/db.py (session)
```

| 層 | 職責 | 絕對禁止 |
|----|------|---------|
| `cli/` | 參數解析、呼叫 service、印出結果 | 業務邏輯、直接操作 DB |
| `services/` | 所有業務邏輯、DB 查詢 | 直接 I/O、呼叫 display |
| `models/` | ORM 定義、關聯、欄位 | 業務邏輯、查詢 |
| `utils/` | display、pdf_builder、db session | 業務邏輯 |

### Session 管理

所有 DB 操作透過 `utils/db.py` 的 `get_session()` context manager，CLI 層負責開啟：

```python
with get_session() as session:
    result = SomeService(session).some_method(data)
```

- context manager 結束自動 commit；任何 exception 自動 rollback
- **service 內只用 `session.flush()`**，不可 `session.commit()`
- Service class 接受 `Session` 注入：`def __init__(self, session: Session) -> None`

### 錯誤處理慣例

- Service 層：找不到資源或業務規則違反 → `raise ValueError("中文訊息")`
- CLI 層：catch ValueError → `display.error(str(e))` + `raise typer.Exit(1)`

### Service 共同 Pattern

```python
def _get_or_raise(self, id: int) -> Model:
    obj = self._session.get(Model, id)
    if not obj:
        raise ValueError(f"找不到 id={id}")
    return obj

# PATCH 語義 update
for key, val in schema.model_dump(exclude_none=True).items():
    setattr(obj, key, val)
```

### Schema 設計

- `Create` — 必填欄位 + 最小驗證
- `Update` — 所有欄位 `Optional`，實現 PATCH 語義
- `Read` — `model_config = ConfigDict(from_attributes=True)`

所有函式必須標注參數與回傳型別，包含 `-> None`。

---

## 關鍵業務規則

### 會議狀態流轉（在 MeetingService 中強制）

```
scheduled → in_progress  (start)
in_progress → completed  (end)
scheduled / in_progress → cancelled  (cancel)
completed → 無法取消（raise ValueError）
```

### 逐字稿

每個 meeting 只有一份逐字稿；重複 import 會刪除舊的再新增。支援三種格式：

```
[00:01:23] 張三: 內容
張三 (00:01:23): 內容
張三: 內容
```

無法匹配的行 append 到前一個 segment（continuation）。

### 議程排序

`AgendaItem.order` 新增時自動指派（目前最大值 + 1）。`agenda reorder <meeting_id> "3,1,2"` 接受以逗號分隔的 ID 列表，依序重設 order。

### PDF 匯出字型解析順序

1. `assets/fonts/NotoSansTC-Regular.ttf`（優先）
2. `C:/Windows/Fonts/kaiu.ttf`（Windows 標楷體，fallback）

兩者都不存在時 export 拋出 `FileNotFoundError`。

---

## 資料庫初始化

`init_db()` 在 `main.py` 的 `@app.callback` 中呼叫，每次 CLI 啟動時執行，使用 `Base.metadata.create_all()` 建立尚未存在的資料表，不會影響已有資料。
