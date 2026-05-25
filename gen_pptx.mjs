import pptxgen from "pptxgenjs";

const prs = new pptxgen();

// ── 全域設定 ──────────────────────────────────────────
prs.layout = "LAYOUT_WIDE"; // 16:9

const C = {
  navy:    "0D1B2A",
  blue:    "1565C0",
  cyan:    "00B4D8",
  white:   "FFFFFF",
  light:   "F0F4F8",
  gray:    "64748B",
  accent:  "00E5FF",
  green:   "00C853",
  yellow:  "FFD600",
  red:     "FF5252",
  // 暗色/中間色（替代 alpha 混色）
  blueHdr: "1044A0",   // C.blue 標頭用
  cyanHdr: "0090B0",   // C.cyan 標頭用
  greenHdr:"009840",   // C.green 標頭用
  redHdr:  "CC3030",   // C.red 標頭用
  dimBlue: "0A2550",   // 暗藍邊框
  dimCyan: "00617A",
  dimGreen:"006030",
  dimRed:  "801A1A",
  dimGray: "3D454E",
  dimYellow:"1A1500",
  statYellow:"2D2400",
  statCyan:  "001A20",
  statGreen: "001A0A",
  statRed:   "200000",
};

const FONT = "Calibri";

// ── 共用 helpers ──────────────────────────────────────
function addSlide(opts = {}) {
  const slide = prs.addSlide();
  // 深色背景
  slide.addShape(prs.ShapeType.rect, {
    x: 0, y: 0, w: "100%", h: "100%",
    fill: { color: opts.bg || C.navy },
    line: { color: opts.bg || C.navy },
  });
  return slide;
}

function accent(slide, y = 0.55) {
  slide.addShape(prs.ShapeType.rect, {
    x: 0.5, y, w: 0.08, h: 0.45,
    fill: { color: C.cyan },
    line: { color: C.cyan },
  });
}

function heading(slide, text, y = 0.4) {
  accent(slide, y);
  slide.addText(text, {
    x: 0.72, y, w: 11, h: 0.55,
    fontSize: 24, bold: true, color: C.white, fontFace: FONT,
  });
}

function divider(slide, y) {
  slide.addShape(prs.ShapeType.line, {
    x: 0.5, y, w: 12.33, h: 0,
    line: { color: C.cyan, width: 1.5, dashType: "solid" },
  });
}

// ─────────────────────────────────────────────────────
// SLIDE 1 — 封面
// ─────────────────────────────────────────────────────
{
  const s = addSlide();

  // 裝飾方塊（左側）
  s.addShape(prs.ShapeType.rect, {
    x: 0, y: 0, w: 0.25, h: "100%",
    fill: { color: C.blue }, line: { color: C.blue },
  });
  s.addShape(prs.ShapeType.rect, {
    x: 0.25, y: 0, w: 0.06, h: "100%",
    fill: { color: C.cyan }, line: { color: C.cyan },
  });

  // 主標題
  s.addText("meet-record_system", {
    x: 1, y: 1.5, w: 11.3, h: 1.1,
    fontSize: 44, bold: true, color: C.white, fontFace: FONT,
  });

  // 副標題
  s.addText("會議全週期管理工具", {
    x: 1, y: 2.65, w: 11.3, h: 0.7,
    fontSize: 28, color: C.cyan, fontFace: FONT,
  });

  // 說明
  s.addText("技術架構 ／ 功能介紹 ／ 使用方式", {
    x: 1, y: 3.45, w: 11.3, h: 0.5,
    fontSize: 16, color: C.gray, fontFace: FONT,
  });

  // 底部標語
  s.addShape(prs.ShapeType.rect, {
    x: 0, y: 6.8, w: "100%", h: 0.7,
    fill: { color: C.blue }, line: { color: C.blue },
  });
  s.addText("Python CLI  ·  SQLAlchemy 2.0  ·  Pydantic v2  ·  Typer  ·  Rich  ·  fpdf2", {
    x: 0.5, y: 6.85, w: 12.3, h: 0.55,
    fontSize: 13, color: C.accent, fontFace: FONT, align: "center",
  });
}

// ─────────────────────────────────────────────────────
// SLIDE 2 — 專案概覽
// ─────────────────────────────────────────────────────
{
  const s = addSlide();
  heading(s, "專案概覽");
  divider(s, 1.05);

  s.addText("meet-record_system 是以 Python CLI 為核心的會議全週期管理工具。\n從建立會議、管理議程、記錄筆記、追蹤待辦事項，到匯入逐字稿、匯出繁體中文 PDF 報告，一條指令完成。", {
    x: 0.5, y: 1.2, w: 12.3, h: 1.1,
    fontSize: 15, color: C.light, fontFace: FONT, paraSpaceAfter: 4,
  });

  const features = [
    { icon: "📋", title: "會議管理",    desc: "建立、狀態流轉、刪除" },
    { icon: "👥", title: "參與者管理",  desc: "角色指派與管理" },
    { icon: "📌", title: "議程管理",    desc: "排序、標記完成" },
    { icon: "📝", title: "會議記錄",    desc: "Append-only 筆記" },
    { icon: "✅", title: "待辦事項",    desc: "負責人、截止日、狀態" },
    { icon: "🎙", title: "逐字稿",      desc: "三種格式解析" },
    { icon: "📄", title: "PDF 匯出",    desc: "繁體中文全報告" },
  ];

  features.forEach((f, i) => {
    const col = i % 4;
    const row = Math.floor(i / 4);
    const x = 0.5 + col * 3.15;
    const y = 2.55 + row * 1.65;
    s.addShape(prs.ShapeType.roundRect, {
      x, y, w: 3, h: 1.4, rectRadius: 0.12,
      fill: { color: "0F2744" }, line: { color: C.blue, width: 1.5 },
    });
    s.addText(f.icon + "  " + f.title, {
      x: x + 0.1, y: y + 0.15, w: 2.8, h: 0.45,
      fontSize: 14, bold: true, color: C.cyan, fontFace: FONT,
    });
    s.addText(f.desc, {
      x: x + 0.1, y: y + 0.65, w: 2.8, h: 0.45,
      fontSize: 12, color: C.light, fontFace: FONT,
    });
  });
}

// ─────────────────────────────────────────────────────
// SLIDE 3 — 技術棧
// ─────────────────────────────────────────────────────
{
  const s = addSlide();
  heading(s, "技術棧");
  divider(s, 1.05);

  const stack = [
    { layer: "CLI 介面",    pkg: "Typer",           ver: "≥ 0.12",  color: C.blue   },
    { layer: "終端機顯示",  pkg: "Rich",            ver: "≥ 13.0",  color: C.cyan   },
    { layer: "ORM",         pkg: "SQLAlchemy 2.0",  ver: "≥ 2.0",   color: C.green  },
    { layer: "資料庫",      pkg: "SQLite",          ver: "內建",     color: C.yellow },
    { layer: "資料驗證",    pkg: "Pydantic v2",     ver: "≥ 2.0",   color: C.accent },
    { layer: "PDF 輸出",    pkg: "fpdf2",           ver: "≥ 2.7",   color: C.red    },
  ];

  stack.forEach((item, i) => {
    const y = 1.3 + i * 0.87;
    // 彩色側邊條
    s.addShape(prs.ShapeType.rect, {
      x: 0.5, y, w: 0.12, h: 0.65,
      fill: { color: item.color }, line: { color: item.color },
    });
    // 層級標籤
    s.addText(item.layer, {
      x: 0.75, y: y + 0.08, w: 2.8, h: 0.45,
      fontSize: 13, color: C.gray, fontFace: FONT,
    });
    // 套件名稱
    s.addText(item.pkg, {
      x: 3.7, y: y + 0.08, w: 4, h: 0.45,
      fontSize: 15, bold: true, color: C.white, fontFace: FONT,
    });
    // 版本
    s.addText(item.ver, {
      x: 8.5, y: y + 0.08, w: 3.5, h: 0.45,
      fontSize: 13, color: item.color, fontFace: FONT,
    });
    if (i < stack.length - 1) {
      s.addShape(prs.ShapeType.line, {
        x: 0.5, y: y + 0.7, w: 12.3, h: 0,
        line: { color: "1E3A5F", width: 1 },
      });
    }
  });
}

// ─────────────────────────────────────────────────────
// SLIDE 4 — 系統分層架構
// ─────────────────────────────────────────────────────
{
  const s = addSlide();
  heading(s, "系統分層架構");
  divider(s, 1.05);

  const layers = [
    { name: "CLI 層",      desc: "Typer subcommand groups\n參數解析、呼叫 service、印出結果",     color: C.blue,   x: 0.5  },
    { name: "Service 層",  desc: "所有業務邏輯、DB 查詢\n唯一可操作 DB 的地方",                   color: C.cyan,   x: 3.4  },
    { name: "ORM 層",      desc: "SQLAlchemy 2.0 Models\n純定義：欄位、關聯",                     color: C.green,  x: 6.3  },
    { name: "資料庫",      desc: "SQLite\nmeet_record.db",                                        color: C.yellow, x: 9.2  },
  ];

  layers.forEach((l, i) => {
    const y = 1.6;
    s.addShape(prs.ShapeType.roundRect, {
      x: l.x, y, w: 2.7, h: 2.2, rectRadius: 0.15,
      fill: { color: "0F2744" }, line: { color: l.color, width: 2 },
    });
    s.addShape(prs.ShapeType.rect, {
      x: l.x, y, w: 2.7, h: 0.55, rectRadius: 0,
      fill: { color: l.color }, line: { color: l.color },
    });
    s.addText(l.name, {
      x: l.x, y: y + 0.05, w: 2.7, h: 0.45,
      fontSize: 14, bold: true, color: C.navy, fontFace: FONT, align: "center",
    });
    s.addText(l.desc, {
      x: l.x + 0.1, y: y + 0.65, w: 2.5, h: 1.35,
      fontSize: 12, color: C.light, fontFace: FONT, align: "center",
    });

    // 箭頭
    if (i < layers.length - 1) {
      s.addShape(prs.ShapeType.line, {
        x: l.x + 2.7, y: y + 1.0, w: 0.7, h: 0,
        line: { color: C.cyan, width: 2, endArrowType: "triangle" },
      });
    }
  });

  // Session 管理說明
  s.addShape(prs.ShapeType.roundRect, {
    x: 0.5, y: 4.1, w: 12.3, h: 1.2, rectRadius: 0.1,
    fill: { color: "0A1628" }, line: { color: C.blue, width: 1 },
  });
  s.addText("Session 管理原則", {
    x: 0.7, y: 4.2, w: 4, h: 0.35,
    fontSize: 13, bold: true, color: C.cyan, fontFace: FONT,
  });
  s.addText(
    "• 所有 DB 操作透過 utils/db.py 的 get_session() context manager\n" +
    "• commit 在 context manager 結束時自動執行；任何 exception 自動 rollback\n" +
    "• Service 只用 session.flush() 取得 autoincrement ID，不自行 commit",
    {
      x: 0.7, y: 4.58, w: 12, h: 0.65,
      fontSize: 11.5, color: C.light, fontFace: FONT,
    }
  );
}

// ─────────────────────────────────────────────────────
// SLIDE 5 — 目錄結構
// ─────────────────────────────────────────────────────
{
  const s = addSlide();
  heading(s, "目錄結構");
  divider(s, 1.05);

  const structure = [
    { name: "main.py",          desc: "CLI entry point，掛載所有 subcommand groups",   depth: 0 },
    { name: "models/",          desc: "SQLAlchemy ORM 定義（無業務邏輯）",             depth: 0 },
    { name: "schemas/",         desc: "Pydantic v2 schemas（Create / Update / Read）", depth: 0 },
    { name: "services/",        desc: "業務邏輯層（唯一可操作 DB 的地方）",            depth: 0 },
    { name: "cli/",             desc: "Typer subcommand groups（只負責 I/O 轉換）",    depth: 0 },
    { name: "utils/db.py",      desc: "get_session() context manager",                 depth: 1 },
    { name: "utils/display.py", desc: "Rich 渲染（table / panel / error / success）",  depth: 1 },
    { name: "utils/pdf_builder.py", desc: "fpdf2 PDF 組裝，字型自動解析",             depth: 1 },
    { name: "assets/fonts/",    desc: "NotoSansTC-Regular.ttf 字型（PDF 用）",         depth: 0 },
  ];

  structure.forEach((item, i) => {
    const y = 1.25 + i * 0.58;
    const x = 0.5 + item.depth * 0.5;
    s.addText(item.depth > 0 ? "└─ " + item.name : item.name, {
      x, y, w: 3.6, h: 0.45,
      fontSize: 13, bold: item.depth === 0, color: item.depth === 0 ? C.cyan : C.accent,
      fontFace: "Courier New",
    });
    s.addText(item.desc, {
      x: 4.5, y, w: 8.3, h: 0.45,
      fontSize: 12, color: C.light, fontFace: FONT,
    });
  });
}

// ─────────────────────────────────────────────────────
// SLIDE 6 — 會議管理
// ─────────────────────────────────────────────────────
{
  const s = addSlide();
  heading(s, "功能介紹 — 會議管理");
  divider(s, 1.05);

  // 狀態流轉圖
  const states = [
    { label: "scheduled",    color: C.yellow, bg: C.statYellow, x: 0.6,  y: 1.4 },
    { label: "in_progress",  color: C.cyan,   bg: C.statCyan,   x: 4.2,  y: 1.4 },
    { label: "completed",    color: C.green,  bg: C.statGreen,  x: 7.8,  y: 1.4 },
    { label: "cancelled",    color: C.red,    bg: C.statRed,    x: 4.2,  y: 3.0 },
  ];

  states.forEach(st => {
    s.addShape(prs.ShapeType.roundRect, {
      x: st.x, y: st.y, w: 2.8, h: 0.7, rectRadius: 0.35,
      fill: { color: st.bg }, line: { color: st.color, width: 2 },
    });
    s.addText(st.label, {
      x: st.x, y: st.y + 0.12, w: 2.8, h: 0.45,
      fontSize: 14, bold: true, color: st.color, fontFace: FONT, align: "center",
    });
  });

  // 箭頭說明
  const arrows = [
    { x1: 3.4,  y1: 1.75, x2: 4.2,  y2: 1.75, label: "start",  lx: 3.3,  ly: 1.5  },
    { x1: 7.0,  y1: 1.75, x2: 7.8,  y2: 1.75, label: "end",    lx: 6.95, ly: 1.5  },
    { x1: 3.4,  y1: 1.95, x2: 4.1,  y2: 3.1,  label: "cancel", lx: 3.0,  ly: 2.4  },
    { x1: 7.0,  y1: 1.95, x2: 5.0,  y2: 3.0,  label: "cancel", lx: 6.5,  ly: 2.4  },
  ];
  arrows.forEach(a => {
    s.addShape(prs.ShapeType.line, {
      x: a.x1, y: a.y1, w: a.x2 - a.x1, h: a.y2 - a.y1,
      line: { color: C.gray, width: 1.5, endArrowType: "triangle" },
    });
    s.addText(a.label, {
      x: a.lx, y: a.ly, w: 1.5, h: 0.3,
      fontSize: 11, color: C.gray, fontFace: FONT, italic: true,
    });
  });

  // 指令列表
  const cmds = [
    { cmd: "meeting list [--status]",                      desc: "列出所有會議，可篩選狀態" },
    { cmd: "meeting create --title ... --at ...",          desc: "建立會議（標題、時間必填）" },
    { cmd: "meeting show <id>",                            desc: "查看詳情（含參與者、議程、記錄、待辦）" },
    { cmd: "meeting edit <id> --title --at",               desc: "編輯會議欄位" },
    { cmd: "meeting start / end / cancel <id>",            desc: "觸發狀態流轉" },
    { cmd: "meeting delete <id> [--yes]",                  desc: "刪除（含確認提示）" },
    { cmd: "meeting export <id> [--output] [--no-transcript]", desc: "匯出 PDF 報告" },
  ];

  s.addShape(prs.ShapeType.rect, {
    x: 0.5, y: 3.85, w: 12.3, h: 0.35,
    fill: { color: C.blueHdr }, line: { color: C.blue },
  });
  s.addText("指令速查", {
    x: 0.5, y: 3.88, w: 12.3, h: 0.3,
    fontSize: 12, bold: true, color: C.accent, fontFace: FONT, align: "center",
  });

  cmds.forEach((c, i) => {
    const y = 4.25 + i * 0.4;
    s.addText("python main.py " + c.cmd, {
      x: 0.6, y, w: 6.5, h: 0.34,
      fontSize: 11, color: C.cyan, fontFace: "Courier New",
    });
    s.addText(c.desc, {
      x: 7.3, y, w: 5.5, h: 0.34,
      fontSize: 11, color: C.light, fontFace: FONT,
    });
  });
}

// ─────────────────────────────────────────────────────
// SLIDE 7 — 參與者 & 議程
// ─────────────────────────────────────────────────────
{
  const s = addSlide();
  heading(s, "功能介紹 — 參與者 & 議程管理");
  divider(s, 1.05);

  // 左欄：參與者
  s.addShape(prs.ShapeType.rect, {
    x: 0.5, y: 1.2, w: 5.9, h: 0.38,
    fill: { color: C.blueHdr }, line: { color: C.blue },
  });
  s.addText("👥  參與者管理", {
    x: 0.6, y: 1.23, w: 5.7, h: 0.3,
    fontSize: 13, bold: true, color: C.white, fontFace: FONT,
  });

  const pCmds = [
    ["participant add <meeting_id>",    "--name \"張三\" --email ... --role host"],
    ["participant list <meeting_id>",   "列出會議所有參與者"],
    ["participant update <id>",         "--role attendee"],
    ["participant remove <id>",         "移除參與者"],
  ];
  pCmds.forEach(([cmd, desc], i) => {
    const y = 1.7 + i * 0.72;
    s.addText(cmd, {
      x: 0.6, y, w: 5.7, h: 0.35,
      fontSize: 11.5, color: C.cyan, fontFace: "Courier New",
    });
    s.addText(desc, {
      x: 0.6, y: y + 0.35, w: 5.7, h: 0.3,
      fontSize: 11, color: C.light, fontFace: FONT,
    });
  });

  s.addShape(prs.ShapeType.roundRect, {
    x: 0.5, y: 4.7, w: 5.9, h: 0.65, rectRadius: 0.1,
    fill: { color: "0F2744" }, line: { color: C.cyan, width: 1 },
  });
  s.addText("角色值：host ／ attendee ／ optional（預設 attendee）", {
    x: 0.6, y: 4.78, w: 5.7, h: 0.45,
    fontSize: 12, color: C.accent, fontFace: FONT,
  });

  // 右欄：議程
  s.addShape(prs.ShapeType.rect, {
    x: 6.9, y: 1.2, w: 5.9, h: 0.38,
    fill: { color: C.cyanHdr }, line: { color: C.cyan },
  });
  s.addText("📌  議程管理", {
    x: 7.0, y: 1.23, w: 5.7, h: 0.3,
    fontSize: 13, bold: true, color: C.navy, fontFace: FONT,
  });

  const aCmds = [
    ["agenda add <meeting_id>",         "--title ... --owner \"張三\" --duration 20"],
    ["agenda list <meeting_id>",        "列出議程（含順序與完成狀態）"],
    ["agenda done <item_id>",           "標記議程項目完成"],
    ["agenda reorder <id> \"3,1,2\"",   "依 ID 重新排序"],
    ["agenda delete <item_id>",         "刪除議程項目"],
  ];
  aCmds.forEach(([cmd, desc], i) => {
    const y = 1.7 + i * 0.62;
    s.addText(cmd, {
      x: 7.0, y, w: 5.7, h: 0.32,
      fontSize: 11, color: C.cyan, fontFace: "Courier New",
    });
    s.addText(desc, {
      x: 7.0, y: y + 0.32, w: 5.7, h: 0.25,
      fontSize: 11, color: C.light, fontFace: FONT,
    });
  });

  s.addShape(prs.ShapeType.roundRect, {
    x: 6.9, y: 4.7, w: 5.9, h: 0.65, rectRadius: 0.1,
    fill: { color: "0F2744" }, line: { color: C.yellow, width: 1 },
  });
  s.addText("order 自動指派；is_done 預設 false；可透過 reorder 調整順序", {
    x: 7.0, y: 4.78, w: 5.7, h: 0.45,
    fontSize: 12, color: C.yellow, fontFace: FONT,
  });

  // 分隔線
  s.addShape(prs.ShapeType.line, {
    x: 6.7, y: 1.2, w: 0, h: 4.3,
    line: { color: C.blue, width: 1, dashType: "dash" },
  });
}

// ─────────────────────────────────────────────────────
// SLIDE 8 — 記錄 & 待辦事項
// ─────────────────────────────────────────────────────
{
  const s = addSlide();
  heading(s, "功能介紹 — 會議記錄 & 待辦事項");
  divider(s, 1.05);

  // 左：記錄
  s.addShape(prs.ShapeType.rect, {
    x: 0.5, y: 1.2, w: 5.9, h: 0.38,
    fill: { color: C.blueHdr }, line: { color: C.blue },
  });
  s.addText("📝  會議記錄（Notes）", {
    x: 0.6, y: 1.23, w: 5.7, h: 0.3,
    fontSize: 13, bold: true, color: C.white, fontFace: FONT,
  });

  const noteCmds = [
    ["note add <meeting_id>", "--content \"決議：採用方案 A\""],
    ["note list <meeting_id>", "依時間順序列出所有記錄"],
  ];
  noteCmds.forEach(([cmd, desc], i) => {
    const y = 1.7 + i * 0.72;
    s.addText(cmd, { x: 0.6, y, w: 5.7, h: 0.35, fontSize: 11.5, color: C.cyan, fontFace: "Courier New" });
    s.addText(desc, { x: 0.6, y: y + 0.35, w: 5.7, h: 0.3, fontSize: 11, color: C.light, fontFace: FONT });
  });

  s.addShape(prs.ShapeType.roundRect, {
    x: 0.5, y: 3.3, w: 5.9, h: 1.0, rectRadius: 0.1,
    fill: { color: "0A1628" }, line: { color: C.cyan, width: 1 },
  });
  s.addText("Append-Only 設計\n記錄新增後不支援編輯，保留完整歷程", {
    x: 0.6, y: 3.4, w: 5.7, h: 0.75,
    fontSize: 12, color: C.accent, fontFace: FONT,
  });

  // 右：待辦
  s.addShape(prs.ShapeType.rect, {
    x: 6.9, y: 1.2, w: 5.9, h: 0.38,
    fill: { color: C.greenHdr }, line: { color: C.green },
  });
  s.addText("✅  待辦事項（Action Items）", {
    x: 7.0, y: 1.23, w: 5.7, h: 0.3,
    fontSize: 13, bold: true, color: C.navy, fontFace: FONT,
  });

  const actCmds = [
    ["action add <meeting_id>",         "--desc \"整理需求文件\" --owner \"李四\" --due 2026-06-07"],
    ["action list [meeting_id]",        "[--status open] 列出全部或某會議"],
    ["action update <id>",              "--status in_progress"],
    ["action close <id>",               "標記為 done"],
    ["action delete <id>",              "刪除待辦事項"],
  ];
  actCmds.forEach(([cmd, desc], i) => {
    const y = 1.7 + i * 0.6;
    s.addText(cmd, { x: 7.0, y, w: 5.7, h: 0.3, fontSize: 11, color: C.cyan, fontFace: "Courier New" });
    s.addText(desc, { x: 7.0, y: y + 0.3, w: 5.7, h: 0.25, fontSize: 11, color: C.light, fontFace: FONT });
  });

  s.addShape(prs.ShapeType.roundRect, {
    x: 6.9, y: 4.7, w: 5.9, h: 0.65, rectRadius: 0.1,
    fill: { color: "0F2744" }, line: { color: C.green, width: 1 },
  });
  s.addText("狀態值：open ／ in_progress ／ done（預設 open）", {
    x: 7.0, y: 4.78, w: 5.7, h: 0.45,
    fontSize: 12, color: C.green, fontFace: FONT,
  });

  s.addShape(prs.ShapeType.line, {
    x: 6.7, y: 1.2, w: 0, h: 4.3,
    line: { color: C.blue, width: 1, dashType: "dash" },
  });
}

// ─────────────────────────────────────────────────────
// SLIDE 9 — 逐字稿 & PDF 匯出
// ─────────────────────────────────────────────────────
{
  const s = addSlide();
  heading(s, "功能介紹 — 逐字稿 & PDF 匯出");
  divider(s, 1.05);

  // 逐字稿
  s.addShape(prs.ShapeType.rect, {
    x: 0.5, y: 1.2, w: 5.9, h: 0.38,
    fill: { color: C.blueHdr }, line: { color: C.blue },
  });
  s.addText("🎙  逐字稿管理", {
    x: 0.6, y: 1.23, w: 5.7, h: 0.3,
    fontSize: 13, bold: true, color: C.white, fontFace: FONT,
  });

  const tCmds = [
    ["transcript import <meeting_id> path/to/file.txt", "匯入逐字稿（重複匯入覆蓋）"],
    ["transcript show <meeting_id>",                    "顯示逐字稿（含 speaker 分段）"],
  ];
  tCmds.forEach(([cmd, desc], i) => {
    const y = 1.7 + i * 0.65;
    s.addText(cmd, { x: 0.6, y, w: 5.7, h: 0.32, fontSize: 10.5, color: C.cyan, fontFace: "Courier New" });
    s.addText(desc, { x: 0.6, y: y + 0.32, w: 5.7, h: 0.28, fontSize: 11, color: C.light, fontFace: FONT });
  });

  s.addText("支援三種解析格式：", {
    x: 0.6, y: 3.1, w: 5.7, h: 0.35,
    fontSize: 12, bold: true, color: C.accent, fontFace: FONT,
  });
  const formats = [
    "[00:01:23] 張三: 今天來討論...",
    "張三 (00:01:23): 今天來討論...",
    "張三: 今天來討論...",
  ];
  formats.forEach((f, i) => {
    s.addShape(prs.ShapeType.roundRect, {
      x: 0.6, y: 3.5 + i * 0.55, w: 5.7, h: 0.45, rectRadius: 0.08,
      fill: { color: "0A1628" }, line: { color: C.blue, width: 1 },
    });
    s.addText(f, {
      x: 0.75, y: 3.55 + i * 0.55, w: 5.4, h: 0.32,
      fontSize: 11.5, color: C.cyan, fontFace: "Courier New",
    });
  });

  // PDF 匯出
  s.addShape(prs.ShapeType.rect, {
    x: 6.9, y: 1.2, w: 5.9, h: 0.38,
    fill: { color: C.redHdr }, line: { color: C.red },
  });
  s.addText("📄  PDF 匯出", {
    x: 7.0, y: 1.23, w: 5.7, h: 0.3,
    fontSize: 13, bold: true, color: C.white, fontFace: FONT,
  });

  const eCmds = [
    ["meeting export <id>",                            "匯出 PDF（預設輸出路徑）"],
    ["meeting export <id> --output reports/m.pdf",     "指定輸出路徑"],
    ["meeting export <id> --no-transcript",            "不含逐字稿"],
  ];
  eCmds.forEach(([cmd, desc], i) => {
    const y = 1.7 + i * 0.65;
    s.addText(cmd, { x: 7.0, y, w: 5.7, h: 0.32, fontSize: 10.5, color: C.cyan, fontFace: "Courier New" });
    s.addText(desc, { x: 7.0, y: y + 0.32, w: 5.7, h: 0.28, fontSize: 11, color: C.light, fontFace: FONT });
  });

  s.addText("PDF 內容包含：", {
    x: 7.0, y: 3.1, w: 5.7, h: 0.35,
    fontSize: 12, bold: true, color: C.accent, fontFace: FONT,
  });
  const pdfItems = ["會議基本資訊", "參與者名單", "議程項目", "會議記錄", "待辦事項", "逐字稿（可選）"];
  pdfItems.forEach((item, i) => {
    const col = i % 2;
    const row = Math.floor(i / 2);
    s.addShape(prs.ShapeType.roundRect, {
      x: 7.0 + col * 2.95, y: 3.5 + row * 0.55, w: 2.8, h: 0.45, rectRadius: 0.08,
      fill: { color: "0A1628" }, line: { color: C.red, width: 1 },
    });
    s.addText("✓  " + item, {
      x: 7.1 + col * 2.95, y: 3.55 + row * 0.55, w: 2.6, h: 0.32,
      fontSize: 12, color: C.light, fontFace: FONT,
    });
  });

  s.addShape(prs.ShapeType.roundRect, {
    x: 6.9, y: 5.2, w: 5.9, h: 0.6, rectRadius: 0.1,
    fill: { color: "0F2744" }, line: { color: C.red, width: 1 },
  });
  s.addText("字型：NotoSansTC-Regular.ttf（優先）→ kaiu.ttf（fallback）", {
    x: 7.0, y: 5.3, w: 5.7, h: 0.4,
    fontSize: 12, color: C.red, fontFace: FONT,
  });

  s.addShape(prs.ShapeType.line, {
    x: 6.7, y: 1.2, w: 0, h: 4.7,
    line: { color: C.blue, width: 1, dashType: "dash" },
  });
}

// ─────────────────────────────────────────────────────
// SLIDE 10 — 快速開始
// ─────────────────────────────────────────────────────
{
  const s = addSlide();
  heading(s, "使用方式 — 快速開始");
  divider(s, 1.05);

  const steps = [
    {
      step: "01",
      title: "安裝相依套件",
      code: "pip install -r requirements.txt",
      color: C.blue,
    },
    {
      step: "02",
      title: "啟動 CLI（資料庫自動建立）",
      code: "python main.py --help",
      color: C.cyan,
    },
    {
      step: "03",
      title: "建立第一個會議",
      code: 'python main.py meeting create --title "Q2 規劃" --at "2026-06-01 10:00" --location "台北3F" --duration 90',
      color: C.green,
    },
    {
      step: "04",
      title: "新增參與者",
      code: 'python main.py participant add 1 --name "張三" --email a@b.com --role host',
      color: C.yellow,
    },
    {
      step: "05",
      title: "開始會議 → 新增記錄 → 結束會議",
      code: "python main.py meeting start 1\npython main.py note add 1 --content \"決議：採用方案 A\"\npython main.py meeting end 1",
      color: C.accent,
    },
    {
      step: "06",
      title: "匯出 PDF 報告",
      code: "python main.py meeting export 1 --output reports/q2.pdf",
      color: C.red,
    },
  ];

  steps.forEach((st, i) => {
    const col = i % 2;
    const row = Math.floor(i / 2);
    const x = 0.5 + col * 6.5;
    const y = 1.25 + row * 1.9;

    s.addShape(prs.ShapeType.roundRect, {
      x, y, w: 6.2, h: 1.75, rectRadius: 0.12,
      fill: { color: "0A1628" }, line: { color: st.color, width: 1.5 },
    });
    // 步驟圓圈
    s.addShape(prs.ShapeType.ellipse, {
      x: x + 0.15, y: y + 0.15, w: 0.5, h: 0.5,
      fill: { color: st.color }, line: { color: st.color },
    });
    s.addText(st.step, {
      x: x + 0.15, y: y + 0.18, w: 0.5, h: 0.38,
      fontSize: 11, bold: true, color: C.navy, fontFace: FONT, align: "center",
    });
    s.addText(st.title, {
      x: x + 0.75, y: y + 0.15, w: 5.3, h: 0.38,
      fontSize: 13, bold: true, color: st.color, fontFace: FONT,
    });
    s.addShape(prs.ShapeType.roundRect, {
      x: x + 0.15, y: y + 0.62, w: 5.9, h: 1.0, rectRadius: 0.08,
      fill: { color: C.navy }, line: { color: st.color, width: 1 },
    });
    s.addText(st.code, {
      x: x + 0.25, y: y + 0.7, w: 5.7, h: 0.85,
      fontSize: 10.5, color: C.cyan, fontFace: "Courier New",
    });
  });
}

// ─────────────────────────────────────────────────────
// SLIDE 11 — 開發規範
// ─────────────────────────────────────────────────────
{
  const s = addSlide();
  heading(s, "開發規範");
  divider(s, 1.05);

  const rules = [
    { layer: "models/",   do: "ORM 定義、關聯、欄位",                        dont: "業務邏輯、DB 查詢"          },
    { layer: "schemas/",  do: "Pydantic 驗證、序列化",                       dont: "操作 DB"                   },
    { layer: "services/", do: "所有業務邏輯、DB 查詢",                       dont: "直接操作 ORM 以外的 I/O"    },
    { layer: "cli/",      do: "參數解析、呼叫 service、印出結果",             dont: "業務邏輯、直接操作 DB"      },
    { layer: "utils/",    do: "純 utility（display、pdf、db session）",       dont: "業務邏輯"                  },
  ];

  s.addShape(prs.ShapeType.rect, {
    x: 0.5, y: 1.2, w: 2.5, h: 0.38,
    fill: { color: C.dimGray }, line: { color: C.gray },
  });
  s.addText("層", { x: 0.5, y: 1.23, w: 2.5, h: 0.3, fontSize: 12, bold: true, color: C.white, fontFace: FONT, align: "center" });
  s.addShape(prs.ShapeType.rect, {
    x: 3.1, y: 1.2, w: 4.5, h: 0.38,
    fill: { color: C.dimGreen }, line: { color: C.green },
  });
  s.addText("✅ 職責", { x: 3.1, y: 1.23, w: 4.5, h: 0.3, fontSize: 12, bold: true, color: C.green, fontFace: FONT, align: "center" });
  s.addShape(prs.ShapeType.rect, {
    x: 7.7, y: 1.2, w: 5.1, h: 0.38,
    fill: { color: C.dimRed }, line: { color: C.red },
  });
  s.addText("❌ 不可做", { x: 7.7, y: 1.23, w: 5.1, h: 0.3, fontSize: 12, bold: true, color: C.red, fontFace: FONT, align: "center" });

  rules.forEach((r, i) => {
    const y = 1.65 + i * 0.82;
    const bg = i % 2 === 0 ? "081220" : "0A1628";
    s.addShape(prs.ShapeType.rect, {
      x: 0.5, y, w: 12.3, h: 0.75,
      fill: { color: bg }, line: { color: C.dimBlue },
    });
    s.addText(r.layer, { x: 0.6, y: y + 0.15, w: 2.3, h: 0.45, fontSize: 13, bold: true, color: C.cyan, fontFace: "Courier New" });
    s.addText(r.do,    { x: 3.1, y: y + 0.15, w: 4.4, h: 0.45, fontSize: 12, color: C.green, fontFace: FONT });
    s.addText(r.dont,  { x: 7.7, y: y + 0.15, w: 4.9, h: 0.45, fontSize: 12, color: C.red, fontFace: FONT });
  });

  // Schema 設計原則
  s.addShape(prs.ShapeType.roundRect, {
    x: 0.5, y: 5.85, w: 12.3, h: 0.75, rectRadius: 0.1,
    fill: { color: "0A1628" }, line: { color: C.accent, width: 1 },
  });
  s.addText("Schema 設計：  Create — 必填 + 最小驗證　｜　Update — 所有欄位 Optional（PATCH 語義）　｜　Read — from_attributes=True", {
    x: 0.7, y: 5.95, w: 12, h: 0.5,
    fontSize: 12, color: C.accent, fontFace: FONT,
  });
}

// ─────────────────────────────────────────────────────
// SLIDE 12 — 未來 Roadmap
// ─────────────────────────────────────────────────────
{
  const s = addSlide();
  heading(s, "未來 Roadmap");
  divider(s, 1.05);

  const versions = [
    {
      ver: "v1.1", title: "搜尋與過濾", color: C.blue,
      items: ["meeting list --keyword 標題搜尋", "action list --overdue 逾期篩選", "日期區間篩選 --from / --to"],
    },
    {
      ver: "v1.2", title: "逐字稿強化", color: C.cyan,
      items: ["SRT 字幕 / Teams / Zoom JSON 格式", "Claude API AI 摘要自動寫入 note", "多語言偵測（中英混合）"],
    },
    {
      ver: "v1.3", title: "資料管理", color: C.green,
      items: ["JSON 匯出 / 匯入（備份用）", "Alembic 資料庫 migration", "meeting clone 複製範本"],
    },
    {
      ver: "v1.4", title: "PDF 強化", color: C.yellow,
      items: ["目錄頁 + 頁碼 anchor", "公司 logo / 浮水印設定", "NotoSansTC Bold 標題字型"],
    },
    {
      ver: "v1.5", title: "整合與通知", color: C.red,
      items: ["iCalendar .ics 匯出", "Webhook 會議提醒", "config.toml 自訂預設值"],
    },
  ];

  versions.forEach((v, i) => {
    const col = i % 3;
    const row = Math.floor(i / 3);
    const x = 0.5 + col * 4.25;
    const y = 1.25 + row * 2.6;
    const w = i >= 3 ? 5.9 : 4.0;
    const xAlt = i >= 3 ? 0.5 + (i - 3) * 6.3 : x;

    s.addShape(prs.ShapeType.roundRect, {
      x: xAlt, y, w: w, h: 2.35, rectRadius: 0.15,
      fill: { color: "0A1628" }, line: { color: v.color, width: 2 },
    });
    s.addShape(prs.ShapeType.roundRect, {
      x: xAlt + 0.15, y: y + 0.12, w: 0.8, h: 0.4, rectRadius: 0.2,
      fill: { color: v.color }, line: { color: v.color },
    });
    s.addText(v.ver, {
      x: xAlt + 0.15, y: y + 0.14, w: 0.8, h: 0.34,
      fontSize: 11, bold: true, color: C.navy, fontFace: FONT, align: "center",
    });
    s.addText(v.title, {
      x: xAlt + 1.05, y: y + 0.14, w: w - 1.2, h: 0.4,
      fontSize: 14, bold: true, color: v.color, fontFace: FONT,
    });
    v.items.forEach((item, j) => {
      s.addText("▸  " + item, {
        x: xAlt + 0.2, y: y + 0.7 + j * 0.53, w: w - 0.35, h: 0.45,
        fontSize: 12, color: C.light, fontFace: FONT,
      });
    });
  });
}

// ─────────────────────────────────────────────────────
// SLIDE 13 — 結語
// ─────────────────────────────────────────────────────
{
  const s = addSlide();

  s.addShape(prs.ShapeType.rect, {
    x: 0, y: 0, w: "100%", h: "100%",
    fill: { color: C.navy }, line: { color: C.navy },
  });
  s.addShape(prs.ShapeType.rect, {
    x: 0, y: 0, w: 0.25, h: "100%",
    fill: { color: C.blue }, line: { color: C.blue },
  });
  s.addShape(prs.ShapeType.rect, {
    x: 0.25, y: 0, w: 0.06, h: "100%",
    fill: { color: C.cyan }, line: { color: C.cyan },
  });

  s.addText("謝謝", {
    x: 1, y: 2.2, w: 11.3, h: 1.0,
    fontSize: 52, bold: true, color: C.white, fontFace: FONT,
  });
  s.addText("meet-record_system  ·  一條指令，完成會議全週期管理", {
    x: 1, y: 3.35, w: 11.3, h: 0.55,
    fontSize: 18, color: C.cyan, fontFace: FONT,
  });

  s.addShape(prs.ShapeType.rect, {
    x: 0, y: 6.5, w: "100%", h: 1.0,
    fill: { color: C.blue }, line: { color: C.blue },
  });
  s.addText("Python CLI  ·  SQLAlchemy 2.0  ·  Pydantic v2  ·  Typer  ·  Rich  ·  fpdf2", {
    x: 0.5, y: 6.62, w: 12.3, h: 0.55,
    fontSize: 14, color: C.accent, fontFace: FONT, align: "center",
  });
}

// ─────────────────────────────────────────────────────
// 輸出
// ─────────────────────────────────────────────────────
await prs.writeFile({ fileName: "meet-record_system_intro.pptx" });
console.log("✅ meet-record_system_intro.pptx 已產生");
