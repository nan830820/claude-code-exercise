"""
meet-record_system 技術架構圖產生器
輸出：meet-record_system_arch.png（300 dpi）
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib import font_manager

# 載入中文字型（優先 NotoSansTC，fallback kaiu.ttf）
import os
_font_candidates = [
    os.path.join(os.path.dirname(__file__), "assets", "fonts", "NotoSansTC-Regular.ttf"),
    r"C:\Windows\Fonts\msjh.ttc",   # 微軟正黑體
    r"C:\Windows\Fonts\kaiu.ttf",   # 標楷體
]
_cjk_font = None
for _fp in _font_candidates:
    if os.path.exists(_fp):
        font_manager.fontManager.addfont(_fp)
        _cjk_font = font_manager.FontProperties(fname=_fp).get_name()
        break

if _cjk_font:
    plt.rcParams["font.family"] = [_cjk_font, "DejaVu Sans"]
else:
    plt.rcParams["font.family"] = "DejaVu Sans"

# ── 色彩定義 ─────────────────────────────────────────
BG      = "#0D1B2A"
NAVY2   = "#0F2744"
CYAN    = "#00B4D8"
CYAN_DK = "#007A99"
TEAL    = "#00897B"
TEAL_DK = "#005A52"
GREEN   = "#2E7D32"
GREEN_DK= "#1B5E20"
PURPLE  = "#6A1B9A"
PURPLE_DK="#4A0072"
YELLOW  = "#FFD600"
RED     = "#EF5350"
GRAY    = "#78909C"
WHITE   = "#F0F4F8"
LIGHT   = "#B0BEC5"
ACCENT  = "#00E5FF"

FIG_W, FIG_H = 20, 13

fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, FIG_W)
ax.set_ylim(0, FIG_H)
ax.axis("off")

# ── 格線背景 ─────────────────────────────────────────
for x in [i * 0.5 for i in range(0, 41)]:
    ax.plot([x, x], [0, FIG_H], color="#1A2E42", lw=0.4, zorder=0)
for y in [i * 0.5 for i in range(0, 27)]:
    ax.plot([0, FIG_W], [y, y], color="#1A2E42", lw=0.4, zorder=0)

# ── 通用繪製函式 ──────────────────────────────────────
def draw_box(ax, x, y, w, h, label, sublabel=None,
             fc=NAVY2, ec=CYAN, lw=1.5, fs=9, fc_text=WHITE,
             radius=0.25, alpha=1.0):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, alpha=alpha, zorder=3
    )
    ax.add_patch(box)
    ty = y + h / 2 + (0.08 if sublabel else 0)
    ax.text(x + w / 2, ty, label, ha="center", va="center",
            fontsize=fs, color=fc_text, fontweight="bold", zorder=4)
    if sublabel:
        ax.text(x + w / 2, y + h / 2 - 0.18, sublabel, ha="center", va="center",
                fontsize=7, color=LIGHT, zorder=4)

def draw_layer_bg(ax, x, y, w, h, title, color, title_color=None):
    # 外框
    outer = FancyBboxPatch(
        (x - 0.05, y - 0.05), w + 0.1, h + 0.1,
        boxstyle="round,pad=0,rounding_size=0.3",
        facecolor=color + "22", edgecolor=color, linewidth=2, zorder=1
    )
    ax.add_patch(outer)
    # 左側色條
    bar = FancyBboxPatch(
        (x - 0.05, y - 0.05), 0.18, h + 0.1,
        boxstyle="round,pad=0,rounding_size=0.15",
        facecolor=color, edgecolor=color, linewidth=0, zorder=2
    )
    ax.add_patch(bar)
    # 層標籤（垂直置中）
    ax.text(x + 0.04, y + h / 2, title,
            ha="center", va="center", fontsize=9, color=title_color or BG,
            fontweight="bold", rotation=90, zorder=5)

def draw_arrow(ax, x1, y1, x2, y2, color=CYAN):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(
                    arrowstyle="->,head_width=0.25,head_length=0.18",
                    color=color, lw=1.8,
                    connectionstyle="arc3,rad=0.0"
                ), zorder=6)

# ═══════════════════════════════════════════════════════
# 版面配置
#  x: 0.3(左邊距) ~ 15.6(主區右緣) | 16.2~19.4(Utils)
#  Layers from top:
#   Title      y=11.9
#   CLI        y=10.2 ~ 11.5  (h=1.3)
#   arrow      y=10.0
#   Service    y=8.2  ~ 9.9   (h=1.7)
#   arrow      y=8.0
#   ORM/Schema y=5.6  ~ 7.8   (h=2.2)
#   arrow      y=5.4
#   Database   y=4.2  ~ 5.2   (h=1.0)
# ═══════════════════════════════════════════════════════

LEFT = 0.55
MAIN_W = 15.1

# ── 標題 ─────────────────────────────────────────────
ax.text(FIG_W / 2, 12.45, "meet-record_system",
        ha="center", va="center", fontsize=24, color=ACCENT,
        fontweight="bold", zorder=5)
ax.text(FIG_W / 2, 11.95, "技術架構圖  |  Technical Architecture",
        ha="center", va="center", fontsize=11, color=GRAY, zorder=5)
ax.plot([1.5, FIG_W - 1.5], [11.72, 11.72], color=CYAN_DK, lw=1, zorder=5)

# ══════════════════════
# CLI LAYER  y=10.1~11.5
# ══════════════════════
CLI_Y, CLI_H = 10.1, 1.35
draw_layer_bg(ax, LEFT, CLI_Y, MAIN_W, CLI_H, "CLI", CYAN, BG)

cli_items = [
    ("meeting_cli", "會議管理"),
    ("participant_cli", "參與者"),
    ("agenda_cli", "議程"),
    ("note_cli", "記錄"),
    ("action_cli", "待辦事項"),
    ("transcript_cli", "逐字稿"),
]
box_w = 2.1
gap = (MAIN_W - 0.35 - len(cli_items) * box_w) / (len(cli_items) - 1)
for i, (name, sub) in enumerate(cli_items):
    bx = LEFT + 0.35 + i * (box_w + gap)
    draw_box(ax, bx, CLI_Y + 0.18, box_w, 0.95,
             name, sub, fc="#0A2535", ec=CYAN, lw=1.5, fs=8.5)

# Typer badge
ax.text(LEFT + MAIN_W - 0.12, CLI_Y + CLI_H - 0.22,
        "Typer", ha="right", va="center",
        fontsize=8, color=CYAN, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.2", fc="#0A2535", ec=CYAN, lw=1), zorder=5)

# ── 箭頭 CLI → Service ───────────────────────────────
arrow_x = LEFT + MAIN_W / 2
draw_arrow(ax, arrow_x, CLI_Y, arrow_x, CLI_Y - 0.18, CYAN)
ax.text(arrow_x + 0.15, CLI_Y - 0.09, "呼叫 service",
        ha="left", va="center", fontsize=7.5, color=GRAY, zorder=5)

# ══════════════════════
# SERVICE LAYER  y=8.0~9.8
# ══════════════════════
SVC_Y, SVC_H = 8.0, 1.75
draw_layer_bg(ax, LEFT, SVC_Y, MAIN_W, SVC_H, "Service", TEAL, WHITE)

svc_items = [
    ("MeetingService",    "會議狀態流轉"),
    ("ParticipantService","角色管理"),
    ("AgendaService",     "議程排序"),
    ("NoteService",       "Append-only"),
    ("ActionItemService", "待辦追蹤"),
    ("TranscriptService", "Speaker解析"),
    ("ExportService",     "PDF 匯出"),
]
svc_w = 1.92
svc_gap = (MAIN_W - 0.35 - len(svc_items) * svc_w) / (len(svc_items) - 1)
for i, (name, sub) in enumerate(svc_items):
    bx = LEFT + 0.35 + i * (svc_w + svc_gap)
    draw_box(ax, bx, SVC_Y + 0.2, svc_w, 1.3,
             name, sub, fc="#0A2030", ec=TEAL, lw=1.5, fs=8)

# Session badge
ax.text(LEFT + MAIN_W - 0.12, SVC_Y + SVC_H - 0.22,
        "Session注入", ha="right", va="center",
        fontsize=8, color=TEAL,
        bbox=dict(boxstyle="round,pad=0.2", fc="#0A2030", ec=TEAL, lw=1), zorder=5)

# ── 箭頭 Service → ORM ──────────────────────────────
draw_arrow(ax, arrow_x, SVC_Y, arrow_x, SVC_Y - 0.18, TEAL)
ax.text(arrow_x + 0.15, SVC_Y - 0.09, "ORM 操作",
        ha="left", va="center", fontsize=7.5, color=GRAY, zorder=5)

# ══════════════════════
# ORM + SCHEMA LAYER  y=5.4~7.7
# ══════════════════════
ORM_Y, ORM_H = 5.4, 2.2
draw_layer_bg(ax, LEFT, ORM_Y, MAIN_W, ORM_H, "ORM / Schema", GREEN, WHITE)

# 左：Models
model_items = [
    ("Meeting", ""), ("Participant", ""), ("AgendaItem", ""),
    ("MeetingNote", ""), ("ActionItem", ""), ("Transcript", ""), ("TranscriptSegment", ""),
]
mdl_w = 1.73
MODELS_START = LEFT + 0.35
MODELS_END   = LEFT + 0.35 + 7 * mdl_w + 6 * 0.07
for i, (name, _) in enumerate(model_items):
    bx = MODELS_START + i * (mdl_w + 0.07)
    draw_box(ax, bx, ORM_Y + 1.08, mdl_w, 0.85,
             name, fc="#0A1E10", ec=GREEN, lw=1.5, fs=8.5)

# Models 標籤
ax.text(MODELS_START + (7 * mdl_w + 6 * 0.07) / 2, ORM_Y + 0.68,
        "Models  (SQLAlchemy 2.0  ·  DeclarativeBase)",
        ha="center", va="center", fontsize=9, color="#66BB6A",
        fontweight="bold", zorder=5)

# 分隔線
MID_X = LEFT + 0.35 + 7 * mdl_w + 6 * 0.07 + 0.2
ax.plot([MID_X, MID_X], [ORM_Y + 0.1, ORM_Y + ORM_H - 0.1],
        color=GREEN_DK, lw=1.2, linestyle="--", zorder=4)

# 右：Schemas
schema_items = [
    ("MeetingSchema", "Create/Update/Read"),
    ("ParticipantSchema", "role: Enum"),
    ("AgendaItemSchema", "order: auto"),
    ("NoteSchema", "append-only"),
    ("ActionItemSchema", "status: Enum"),
    ("TranscriptSchema", "segments[]"),
]
SCH_START = MID_X + 0.25
sch_total_w = LEFT + MAIN_W - SCH_START - 0.05
sch_w = (sch_total_w - 5 * 0.07) / 6
for i, (name, sub) in enumerate(schema_items):
    bx = SCH_START + i * (sch_w + 0.07)
    draw_box(ax, bx, ORM_Y + 1.08, sch_w, 0.85,
             name, sub, fc="#12100E", ec="#8D6E63", lw=1.5, fs=7.8,
             fc_text="#FFCCBC")

ax.text(SCH_START + sch_total_w / 2, ORM_Y + 0.68,
        "Schemas  (Pydantic v2  ·  model_config=from_attributes)",
        ha="center", va="center", fontsize=9, color="#FFAB91",
        fontweight="bold", zorder=5)

# ── 箭頭 ORM → DB ────────────────────────────────────
draw_arrow(ax, arrow_x, ORM_Y, arrow_x, ORM_Y - 0.2, GREEN)
ax.text(arrow_x + 0.15, ORM_Y - 0.11, "create_all / CRUD",
        ha="left", va="center", fontsize=7.5, color=GRAY, zorder=5)

# ══════════════════════
# DATABASE LAYER  y=4.0~4.95
# ══════════════════════
DB_Y, DB_H = 4.0, 0.9
DB_CX = LEFT + MAIN_W / 2
DB_W  = 5.0

# 外框
draw_box(ax, DB_CX - DB_W / 2, DB_Y, DB_W, DB_H,
         "",
         fc="#0A1520", ec=YELLOW, lw=2, radius=0.2)

# 圓柱頂橢圓
ellipse_top = mpatches.Ellipse(
    (DB_CX - 1.2, DB_Y + DB_H / 2), 0.8, 0.45,
    facecolor="#1A2C1A", edgecolor=YELLOW, linewidth=1.5, zorder=4
)
ax.add_patch(ellipse_top)
ellipse_body = mpatches.Ellipse(
    (DB_CX - 1.2, DB_Y + DB_H / 2), 0.8, 0.28,
    facecolor="#1A2C1A", edgecolor=YELLOW, linewidth=1, zorder=5
)
ax.add_patch(ellipse_body)
# 圓柱側邊
ax.plot([DB_CX - 1.6, DB_CX - 1.6], [DB_Y + DB_H / 2 - 0.18, DB_Y + DB_H / 2 + 0.18],
        color=YELLOW, lw=1.5, zorder=4)
ax.plot([DB_CX - 0.8, DB_CX - 0.8], [DB_Y + DB_H / 2 - 0.18, DB_Y + DB_H / 2 + 0.18],
        color=YELLOW, lw=1.5, zorder=4)

ax.text(DB_CX, DB_Y + DB_H / 2 + 0.12, "SQLite",
        ha="center", va="center", fontsize=13, color=YELLOW,
        fontweight="bold", zorder=5)
ax.text(DB_CX, DB_Y + DB_H / 2 - 0.2, "meet_record.db",
        ha="center", va="center", fontsize=9, color=LIGHT,
        fontfamily="monospace", zorder=5)

# init_db 說明
ax.text(DB_CX + DB_W / 2 + 0.2, DB_Y + DB_H / 2,
        "init_db() → Base.metadata.create_all()\n每次 CLI 啟動自動建立缺少的資料表",
        ha="left", va="center", fontsize=8, color=GRAY, zorder=5)

# ══════════════════════
# UTILS 側欄  x=16.2~19.3
# ══════════════════════
UTL_X, UTL_Y = 16.3, 5.9
UTL_W, UTL_H = 2.9, 5.2

draw_layer_bg(ax, UTL_X, UTL_Y, UTL_W, UTL_H, "Utils", PURPLE, WHITE)

utils_items = [
    ("db.py", "get_session()\ncontext manager\nauto commit/rollback"),
    ("display.py", "Rich Console\ntable / panel\nerror / success"),
    ("pdf_builder.py", "fpdf2 PDF\nNotoSansTC → kaiu.ttf\nfallback 字型"),
]
uh = (UTL_H - 0.6) / 3 - 0.12
for i, (name, desc) in enumerate(utils_items):
    uy = UTL_Y + 0.35 + i * (uh + 0.18)
    draw_box(ax, UTL_X + 0.35, uy, UTL_W - 0.4, uh,
             name, fc="#1A0A2E", ec=PURPLE, lw=1.5, fs=9.5)
    ax.text(UTL_X + 0.35 + (UTL_W - 0.4) / 2, uy + uh / 2 - 0.25,
            desc, ha="center", va="center",
            fontsize=7.5, color=LIGHT, zorder=5)

# Utils 連線到 Service 層
ax.annotate("", xy=(LEFT + MAIN_W, SVC_Y + SVC_H / 2),
            xytext=(UTL_X, UTL_Y + UTL_H * 0.65),
            arrowprops=dict(
                arrowstyle="->,head_width=0.2,head_length=0.15",
                color=PURPLE, lw=1.4,
                connectionstyle="arc3,rad=-0.2"
            ), zorder=6)

# Utils 連線到 CLI 層
ax.annotate("", xy=(LEFT + MAIN_W, CLI_Y + CLI_H * 0.4),
            xytext=(UTL_X, UTL_Y + UTL_H * 0.9),
            arrowprops=dict(
                arrowstyle="->,head_width=0.2,head_length=0.15",
                color=PURPLE, lw=1.4,
                connectionstyle="arc3,rad=-0.15"
            ), zorder=6)

# ══════════════════════
# 圖例 (legend)
# ══════════════════════
legend_items = [
    (CYAN,    "CLI Layer"),
    (TEAL,    "Service Layer"),
    (GREEN,   "ORM Models"),
    ("#8D6E63","Pydantic Schemas"),
    (YELLOW,  "SQLite Database"),
    (PURPLE,  "Utilities"),
]
lx, ly = 0.6, 3.5
for i, (color, label) in enumerate(legend_items):
    dot = mpatches.FancyBboxPatch(
        (lx + i * 2.55, ly - 0.12), 0.4, 0.28,
        boxstyle="round,pad=0.03", facecolor=color,
        edgecolor="none", zorder=5
    )
    ax.add_patch(dot)
    ax.text(lx + i * 2.55 + 0.52, ly + 0.02, label,
            ha="left", va="center", fontsize=8, color=LIGHT, zorder=5)

# 底部版本標註
ax.text(FIG_W / 2, 0.25,
        "SQLAlchemy 2.0  ·  Pydantic v2  ·  Typer  ·  Rich  ·  fpdf2  ·  Python 3.10+",
        ha="center", va="center", fontsize=8.5, color=GRAY, zorder=5)
ax.plot([1.5, FIG_W - 1.5], [0.5, 0.5], color="#1A2E42", lw=1, zorder=5)

# ── 輸出 ─────────────────────────────────────────────
out = "meet-record_system_arch.png"
fig.savefig(out, dpi=300, bbox_inches="tight",
            facecolor=BG, edgecolor="none")
plt.close(fig)
print(f"✅ 架構圖已輸出：{out}")
