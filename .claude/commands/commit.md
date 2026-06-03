# /commit — 產生規範化 Git Commit

依照專案 commit 規範，自動分析目前變更並生成格式化的 commit message，然後執行 commit。

## 步驟

1. 執行 `git status` 與 `git diff --staged`（若無 staged 則用 `git diff`）確認變更內容
2. 若完全沒有變更，告知使用者並停止
3. 依照下方格式生成 commit message
4. 向使用者確認 message 後執行 `git commit`

## Commit 格式

```
<type>(<scope>): <摘要>

## 修改功能
- <具體改動 1>
- <具體改動 2>

## 結果
- <產出或影響 1>
- <產出或影響 2>
```

### type 規則

| type | 適用情境 |
|------|---------|
| `feat` | 新增功能 |
| `fix` | 修復 bug |
| `refactor` | 重構（不影響對外行為） |
| `docs` | 僅文件變更 |
| `style` | 排版、格式（不含邏輯） |
| `test` | 新增或修改測試 |
| `chore` | 建置設定、依賴更新等雜項 |

### scope 規則（本專案）

| scope | 適用範圍 |
|-------|---------|
| `web-ui` | Flask 路由、Jinja2 模板、CSS |
| `cli` | Typer CLI 指令 |
| `service` | services/ 業務邏輯層 |
| `model` | models/ ORM 定義 |
| `schema` | schemas/ Pydantic schema |
| `db` | 資料庫、migration |
| `export` | PDF 匯出 |
| `transcript` | 逐字稿相關 |
| `ai` | Anthropic API 整合 |
| `config` | 設定檔、環境變數 |
| `deps` | requirements.txt 依賴 |

### 撰寫原則

- **摘要**：動詞開頭，繁體中文，不超過 50 字
- **修改功能**：條列每個實際改動的檔案或邏輯，說明「做了什麼」
- **結果**：說明這些改動帶來的效果或影響，說明「達成了什麼」
- 若變更橫跨多個 scope，取最主要的一個

## 範例

```
feat(web-ui): 新增 Flatpickr 日曆選擇器與 AI 逐字稿摘要

## 修改功能
- 以 Flatpickr 替換所有 datetime-local / date 輸入欄位
- 新增 POST /meetings/<id>/transcript/summarize 路由
- 在逐字稿 tab 加入「✨ AI 生成會議紀錄」按鈕
- 更新 requirements.txt：新增 anthropic、python-dotenv

## 結果
- 日期選擇改為彈出式日曆，操作更直覺
- 可一鍵生成繁體中文會議摘要、討論事項與行動項目
- 摘要結果暫存於 Flask session，頁面切換後可重新生成
```
