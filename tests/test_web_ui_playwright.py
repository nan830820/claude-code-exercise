"""Playwright E2E tests for meet-record_system Web UI."""

import time
from playwright.sync_api import sync_playwright, expect

BASE = "http://127.0.0.1:5000"
RESULTS = []


def log(label: str, passed: bool, detail: str = ""):
    status = "✅ PASS" if passed else "❌ FAIL"
    msg = f"{status}  {label}"
    if detail:
        msg += f"\n         {detail}"
    RESULTS.append((passed, label, detail))
    print(msg)


def run_tests():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # ── 1. 會議列表頁面載入 ─────────────────────────────
        print("\n=== 1. 會議列表頁面 ===")
        page.goto(BASE)
        page.wait_for_load_state("networkidle")
        title = page.title()
        has_navbar = page.locator(".navbar-brand").count() > 0
        has_filter = page.locator(".filter-tabs").count() > 0
        log("頁面標題含 meet-record", "meet-record" in title, title)
        log("Navbar 存在", has_navbar)
        log("狀態篩選 tabs 存在", has_filter)
        page.screenshot(path="/tmp/01_meetings_list.png", full_page=True)

        # ── 2. 新增會議表單 ─────────────────────────────────
        print("\n=== 2. 新增會議表單 ===")
        page.locator("button", has_text="新增會議").click()
        page.wait_for_timeout(400)
        form_visible = page.locator("#create-form-card.open").count() > 0
        log("新增會議表單展開", form_visible)

        # 填寫表單
        page.locator("input[name='title']").fill("Playwright 測試會議")
        page.wait_for_timeout(300)

        # 觸發 Flatpickr
        dt_input = page.locator(".fp-datetime").first
        dt_input.click()
        page.wait_for_timeout(500)
        flatpickr_open = page.locator(".flatpickr-calendar.open").count() > 0
        log("Flatpickr 日曆開啟", flatpickr_open)

        # 選擇日期（點第一個可選天）
        page.locator(".flatpickr-day:not(.flatpickr-disabled)").first.click()
        page.wait_for_timeout(300)
        # 選擇時間
        hour_input = page.locator(".flatpickr-hour")
        if hour_input.count() > 0:
            hour_input.fill("14")
        minute_input = page.locator(".flatpickr-minute")
        if minute_input.count() > 0:
            minute_input.fill("00")
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)

        dt_value = dt_input.input_value()
        log("日期時間已填入", len(dt_value) > 0, dt_value)
        page.screenshot(path="/tmp/02_create_form.png", full_page=True)

        # 送出表單
        page.locator("input[name='location']").fill("台北辦公室")
        page.locator("button[type='submit']", has_text="建立會議").click()
        page.wait_for_load_state("networkidle")
        url_after = page.url
        log("會議建立後跳轉至詳情頁", "/meetings/" in url_after, url_after)

        meeting_id = url_after.rstrip("/").split("/")[-1]
        page.screenshot(path="/tmp/03_meeting_detail.png", full_page=True)

        # ── 3. Overview tab ─────────────────────────────────
        print("\n=== 3. 各 Tab 功能 ===")
        title_shown = page.locator(".page-title").inner_text()
        log("Overview：會議標題顯示", "Playwright 測試會議" in title_shown, title_shown)

        edit_summary = page.locator("details summary", has_text="編輯資訊")
        log("Overview：編輯資訊折疊存在", edit_summary.count() > 0)

        # ── 參與者 tab ──────────────────────────────────────
        page.locator("a.detail-tab", has_text="參與者").click()
        page.wait_for_load_state("networkidle")
        has_name_input = page.locator("input[name='name']").count() > 0
        log("參與者 tab：新增表單存在", has_name_input)

        page.locator("input[name='name']").fill("測試人員 A")
        page.locator("button[type='submit']", has_text="新增").click()
        page.wait_for_load_state("networkidle")
        has_participant = page.locator("td", has_text="測試人員 A").count() > 0
        log("參與者 tab：新增成功", has_participant)
        page.screenshot(path="/tmp/04_participants.png", full_page=True)

        # ── 議程 tab ────────────────────────────────────────
        page.locator("a.detail-tab", has_text="議程").click()
        page.wait_for_load_state("networkidle")
        has_agenda_input = page.locator("input[name='title']").count() > 0
        log("議程 tab：新增表單存在", has_agenda_input)

        page.locator("input[name='title']").fill("開場白")
        page.locator("button[type='submit']", has_text="新增").click()
        page.wait_for_load_state("networkidle")
        has_agenda = page.locator("td", has_text="開場白").count() > 0
        log("議程 tab：新增成功", has_agenda)

        # ── 記錄 tab ────────────────────────────────────────
        page.locator("a.detail-tab", has_text="記錄").click()
        page.wait_for_load_state("networkidle")
        has_note_area = page.locator("textarea[name='content']").count() > 0
        log("記錄 tab：textarea 存在", has_note_area)

        page.locator("textarea[name='content']").fill("這是一筆測試記錄")
        page.locator("button[type='submit']", has_text="新增記錄").click()
        page.wait_for_load_state("networkidle")
        has_note = page.locator(".note-item-content", has_text="這是一筆測試記錄").count() > 0
        log("記錄 tab：新增成功", has_note)

        # ── 待辦 tab ────────────────────────────────────────
        page.locator("a.detail-tab", has_text="待辦").click()
        page.wait_for_load_state("networkidle")
        has_action_input = page.locator("input[name='description']").count() > 0
        log("待辦 tab：新增表單存在", has_action_input)

        page.locator("input[name='description']").fill("寄送會議記錄")
        # Flatpickr date picker
        due_input = page.locator(".fp-date")
        if due_input.count() > 0:
            due_input.click()
            page.wait_for_timeout(400)
            page.locator(".flatpickr-day:not(.flatpickr-disabled)").first.click()
            page.wait_for_timeout(300)
            page.keyboard.press("Escape")
        page.locator("button[type='submit']", has_text="新增").click()
        page.wait_for_load_state("networkidle")
        has_action = page.locator("td", has_text="寄送會議記錄").count() > 0
        log("待辦 tab：新增成功", has_action)
        page.screenshot(path="/tmp/05_actions.png", full_page=True)

        # ── 逐字稿 tab ──────────────────────────────────────
        page.locator("a.detail-tab", has_text="逐字稿").click()
        page.wait_for_load_state("networkidle")
        has_upload = page.locator("input[type='file']").count() > 0
        log("逐字稿 tab：檔案上傳存在", has_upload)

        # ── 4. 狀態切換 ─────────────────────────────────────
        print("\n=== 4. 狀態切換 ===")
        start_btn = page.locator("button", has_text="開始會議")
        log("開始會議按鈕存在", start_btn.count() > 0)

        if start_btn.count() > 0:
            start_btn.click()
            page.wait_for_load_state("networkidle")
            badge = page.locator(".page-title .badge-cyan").first.inner_text()
            log("狀態切換為「進行中」", "進行中" in badge, badge)

            end_btn = page.locator("button", has_text="結束會議")
            log("結束會議按鈕出現", end_btn.count() > 0)
        page.screenshot(path="/tmp/06_in_progress.png", full_page=True)

        browser.close()

    # ── 結果摘要 ────────────────────────────────────────────
    print("\n" + "=" * 50)
    print("測試結果摘要")
    print("=" * 50)
    passed = sum(1 for r in RESULTS if r[0])
    total = len(RESULTS)
    for ok, label, detail in RESULTS:
        mark = "✅" if ok else "❌"
        print(f"  {mark} {label}")
    print(f"\n總計：{passed}/{total} 通過")
    if passed == total:
        print("🎉 全部測試通過！")
    else:
        print(f"⚠ {total - passed} 項失敗，請檢查截圖 /tmp/*.png")


if __name__ == "__main__":
    run_tests()
