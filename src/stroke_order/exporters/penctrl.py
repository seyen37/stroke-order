"""控筆練習紙（v0.14.310）：可列印的運筆描寫底稿。

使用者 2026-12-13 依「入門筆法訓練全圖解」核准的規格（QODA：入口放 /teach、
多選圖案依序排、滿頁換頁）。圖案全部由幾何算出，不涉及任何字形資料，所以
沒有「標錯字」的風險；要驗的是「每一筆都落在紙張內」與「參數真的生效」。

座標：一頁一張 SVG，單位 mm（``viewBox="0 0 W H"``、``width="Wmm"``），
直接交給 ``multi_page`` 的 PDF／PNG 管線，列印 1:1。

描寫方式（``trace``）：
  full   整組都畫淡灰虛線
  half   只描每組左半（右半留白給學生仿寫；跨中線的單元整個留白）
  start  只留起筆點與方向箭頭
起筆點與箭頭三種模式都畫——低年級靠它知道從哪裡下筆、往哪裡走。

標題與「姓名／日期」走字形路徑（``grid._info_text_paths``），不用 ``<text>``：
伺服器沒有 CJK 字型時 ``<text>`` 會變空框（§5bv）。字形缺席就省略文字，
不以任何符號代替（§87）。
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable

from ..ir import EM_SIZE
from .grid import _cell_content

Point = tuple[float, float]
Stroke = list[Point]

MARGIN_MM = 12.0
HEADER_H_MM = 14.0
TITLE_SIZE_MM = 5.0
TITLE_GAP_MM = 3.0
BLOCK_GAP_MM = 7.0

GUIDE_COLOR = "#9a9a9a"
GUIDE_WIDTH = 0.45
GUIDE_DASH = "1.6 1.2"
START_COLOR = "#c8463d"

SPACINGS_MM = (8, 10, 12, 15)
TRACE_MODES = ("full", "half", "start")


@dataclass
class Figure:
    """一組圖案：局部座標（左上為原點）、高度、筆畫（每筆一條折線，第一點＝起筆）。"""
    height: float
    strokes: list[Stroke] = field(default_factory=list)


def _sample(fn: Callable[[float], Point], t0: float, t1: float, n: int) -> Stroke:
    return [fn(t0 + (t1 - t0) * i / n) for i in range(n + 1)]


# ---------------------------------------------------------------- 圖案 --

def fig_hline(w: float, s: float) -> Figure:
    """直線（橫）：6 條等長等距橫線，左→右。"""
    rows = 6
    return Figure(rows * s, [[(0.0, s * (i + 0.5)), (w, s * (i + 0.5))]
                             for i in range(rows)])


def fig_vline(w: float, s: float) -> Figure:
    """直線（豎）：等距豎線，上→下。"""
    length = 5 * s
    n = max(1, int(w // s))
    pad = (w - (n - 1) * s) / 2
    return Figure(length, [[(pad + i * s, 0.0), (pad + i * s, length)]
                           for i in range(n)])


def fig_grid(w: float, s: float) -> Figure:
    """交叉格：先寫橫、再寫豎，兩端略出頭。"""
    over = 0.3 * s
    rows = 6
    strokes: list[Stroke] = [[(0.0, over + i * s), (w, over + i * s)]
                             for i in range(rows)]
    n = max(2, int((w - 2 * over) // s) + 1)
    span = (n - 1) * s
    pad = (w - span) / 2
    bottom = over + (rows - 1) * s + over
    strokes += [[(pad + i * s, 0.0), (pad + i * s, bottom)] for i in range(n)]
    return Figure(bottom, strokes)


def fig_steps(w: float, s: float) -> Figure:
    """長短漸變：階梯（靠左）、金字塔（置中）、菱形（先長後短）三組並排。"""
    gap = 0.08 * w
    fw = (w - 2 * gap) / 3
    strokes: list[Stroke] = []
    rows = 6
    for i in range(rows):                          # 階梯：左齊，逐條加長
        y = s * (i + 0.5)
        strokes.append([(0.0, y), (fw * (i + 1) / rows, y)])
    x0 = fw + gap
    for i in range(rows):                          # 金字塔：置中，逐條加長
        y, ln = s * (i + 0.5), fw * (i + 1) / rows
        strokes.append([(x0 + (fw - ln) / 2, y), (x0 + (fw + ln) / 2, y)])
    x0 = 2 * (fw + gap)
    lens = (1, 2, 3, 4, 3, 2, 1)                   # 菱形：上下對稱
    for i, k in enumerate(lens):
        y, ln = s * (i + 0.5), fw * k / 4
        strokes.append([(x0 + (fw - ln) / 2, y), (x0 + (fw + ln) / 2, y)])
    return Figure(len(lens) * s, strokes)


def fig_spiral(w: float, s: float) -> Figure:
    """圓圈：同心螺旋一排，從中心往外、順時針三圈。"""
    r = 2.4 * s
    n = max(1, int(w // (2 * r + s)))
    step = w / n
    turns = 3
    strokes: list[Stroke] = []
    for k in range(n):
        cx, cy = step * (k + 0.5), r

        def pt(t: float, cx=cx, cy=cy) -> Point:
            rad = r * t / (2 * math.pi * turns)
            return (cx + rad * math.sin(t), cy - rad * math.cos(t))

        strokes.append(_sample(pt, 0.3, 2 * math.pi * turns, 180))
    return Figure(2 * r, strokes)


def fig_wave(w: float, s: float) -> Figure:
    """波浪：三排正弦波，左→右。"""
    amp, wl, rows, pitch = 0.45 * s, 3 * s, 3, 2 * s
    strokes = []
    for i in range(rows):
        y0 = amp + i * pitch
        strokes.append(_sample(
            lambda x, y0=y0: (x, y0 - amp * math.sin(2 * math.pi * x / wl)),
            0.0, w, 240))
    return Figure(amp * 2 + (rows - 1) * pitch, strokes)


def fig_spring(w: float, s: float) -> Figure:
    """彈簧圈：兩排連續繞圈（長幅擺線），左→右。"""
    r, pitch_loop, rows = 0.9 * s, 1.6 * s, 2
    c = pitch_loop / (2 * math.pi)
    row_pitch = 2 * r + 0.8 * s
    t_end = (w - 2 * r) / c
    strokes = []
    for i in range(rows):
        y0 = r + i * row_pitch

        def pt(t: float, y0=y0) -> Point:
            return (r + c * t - r * math.sin(t), y0 - r * math.cos(t))

        strokes.append(_sample(pt, 0.0, t_end, max(60, int(t_end * 12))))
    return Figure(2 * r + (rows - 1) * row_pitch, strokes)


def fig_turn(w: float, s: float) -> Figure:
    """轉折：橫折（先橫再豎）、豎折（先豎再橫）各一組，層層內縮。"""
    gap = 0.1 * w
    fw = (w - gap) / 2
    n = 5
    h = n * s + 0.5 * s
    strokes: list[Stroke] = []
    for i in range(n):                             # 橫折：轉角在右上，往左下內縮
        y, x = i * s, fw - i * s
        strokes.append([(0.0, y), (x, y), (x, h)])
    x0 = fw + gap
    for i in range(n):                             # 豎折：轉角在左下，往右上內縮
        x, y = x0 + i * s, h - i * s
        strokes.append([(x, 0.0), (x, y), (x0 + fw, y)])
    return Figure(h, strokes)


#: key → (標題, 產生器)。順序＝介面列出的順序。
PATTERNS: dict[str, tuple[str, Callable[[float, float], Figure]]] = {
    "hline": ("橫線", fig_hline),
    "vline": ("豎線", fig_vline),
    "grid": ("交叉格", fig_grid),
    "steps": ("長短漸變", fig_steps),
    "spiral": ("圓圈", fig_spiral),
    "wave": ("波浪", fig_wave),
    "spring": ("彈簧圈", fig_spring),
    "turn": ("轉折", fig_turn),
}


def label_text(header: bool, patterns: list[str]) -> str:
    """需要字形的所有文字（呼叫端據此備字形）。"""
    txt = "".join(PATTERNS[p][0] for p in patterns)
    return txt + ("姓名日期" if header else "")


# ---------------------------------------------------------------- 繪製 --

def _pts(stroke: Stroke, dx: float, dy: float) -> str:
    return " ".join(f"{x + dx:.2f},{y + dy:.2f}" for x, y in stroke)


def _start_mark(stroke: Stroke, dx: float, dy: float) -> str:
    """起筆點＋方向箭頭（箭頭沿起筆方向，往外側平移一點避免蓋住線）。"""
    x0, y0 = stroke[0]
    tx, ty = stroke[-1]
    for x, y in stroke[1:]:                        # 取離起點 ≥2mm 的點定方向
        if math.hypot(x - x0, y - y0) >= 2.0:
            tx, ty = x, y
            break
    ux, uy = tx - x0, ty - y0
    norm = math.hypot(ux, uy) or 1.0
    ux, uy = ux / norm, uy / norm
    nx, ny = uy, -ux                               # 法向（畫在線的左側）
    ax, ay = x0 + dx + nx * 1.8, y0 + dy + ny * 1.8
    bx, by = ax + ux * 4.0, ay + uy * 4.0
    hx1 = bx - ux * 1.3 + nx * 0.8
    hy1 = by - uy * 1.3 + ny * 0.8
    hx2 = bx - ux * 1.3 - nx * 0.8
    hy2 = by - uy * 1.3 - ny * 0.8
    return (f'<circle cx="{x0 + dx:.2f}" cy="{y0 + dy:.2f}" r="0.8"/>'
            f'<path d="M{ax:.2f},{ay:.2f} L{bx:.2f},{by:.2f} '
            f'M{hx1:.2f},{hy1:.2f} L{bx:.2f},{by:.2f} L{hx2:.2f},{hy2:.2f}"/>')


def _half_split(fig: Figure, w: float) -> tuple[list[Stroke], list[Stroke]]:
    """描左半：完全在左半的筆畫整筆描；橫跨全寬的長筆畫（橫線、波浪…）
    裁到中線；其餘跨中線的單元（第二個螺旋、金字塔…）整個留白——
    不讓學生描到「半個圓」。回傳 (整筆描, 裁半描)。"""
    mid, full, clip = w / 2, [], []
    for st in fig.strokes:
        xs = [x for x, _ in st]
        if max(xs) <= mid + 0.5:
            full.append(st)
        elif max(xs) - min(xs) >= 0.6 * w and min(xs) < mid:
            clip.append(st)
    return full, clip


def _guide_group(strokes: list[Stroke], dx: float, dy: float, extra: str = "") -> str:
    if not strokes:
        return ""
    return (f'<g fill="none" stroke="{GUIDE_COLOR}" stroke-width="{GUIDE_WIDTH}" '
            f'stroke-dasharray="{GUIDE_DASH}" stroke-linecap="round" '
            f'stroke-linejoin="round"{extra}>' +
            "".join(f'<polyline points="{_pts(s, dx, dy)}"/>' for s in strokes) +
            "</g>")


def _block_svg(fig: Figure, dx: float, dy: float, w: float, trace: str,
               clip_id: str) -> str:
    parts = []
    if trace == "full":
        parts.append(_guide_group(fig.strokes, dx, dy))
    elif trace == "half":
        full, clip = _half_split(fig, w)
        parts.append(_guide_group(full, dx, dy))
        if clip:
            parts.append(f'<clipPath id="{clip_id}"><rect x="{dx - 2:.2f}" '
                         f'y="{dy - 5:.2f}" width="{w / 2 + 2:.2f}" '
                         f'height="{fig.height + 10:.2f}"/></clipPath>')
            parts.append(_guide_group(clip, dx, dy,
                                      f' clip-path="url(#{clip_id})"'))
    parts.append(
        f'<g fill="{START_COLOR}" stroke="{START_COLOR}" stroke-width="0.3" '
        f'stroke-linecap="round">' +
        "".join(_start_mark(s, dx, dy) for s in fig.strokes) + "</g>")
    return "".join(parts)


def _title(text: str, glyphs: dict, x: float, y: float, size: float) -> str:
    """文字→字形路徑（深灰）。缺字留空位、不補符號（§87）。"""
    scale = size / EM_SIZE
    parts, cx = [], x
    for ch in text:
        g = glyphs.get(ch)
        if g is not None and g.strokes:
            parts.append(f'<g transform="translate({cx:.2f},{y:.2f}) '
                         f'scale({scale:.6f})">{_cell_content(g, "outline")}</g>')
        cx += size
    return "".join(parts)


def render_penctrl_pages(
    patterns: list[str],
    *,
    spacing_mm: float = 10,
    trace: str = "half",
    header: bool = True,
    paper_mm: tuple[float, float] = (210.0, 297.0),
    glyphs: dict | None = None,
) -> list[str]:
    """依序排圖案，滿頁換頁。回傳每頁一張 SVG（mm 單位）。"""
    if not patterns:
        raise ValueError("no patterns")
    unknown = [p for p in patterns if p not in PATTERNS]
    if unknown:
        raise ValueError(f"unknown patterns: {unknown}")
    if trace not in TRACE_MODES:
        raise ValueError(f"unknown trace mode: {trace}")
    glyphs = glyphs or {}
    pw, ph = paper_mm
    w = pw - 2 * MARGIN_MM
    s = float(spacing_mm)

    pages: list[list[str]] = []
    cur: list[str] = []
    y = MARGIN_MM

    def new_page() -> None:
        nonlocal cur, y
        cur = []
        pages.append(cur)
        y = MARGIN_MM
        if header:
            base = MARGIN_MM + 8.0
            cur.append(_title("姓名", glyphs, MARGIN_MM, base - 5.5, 5.5))
            cur.append(_title("日期", glyphs, MARGIN_MM + w * 0.58, base - 5.5, 5.5))
            cur.append(
                f'<g stroke="#777" stroke-width="0.3">'
                f'<line x1="{MARGIN_MM + 13:.2f}" y1="{base + 0.8:.2f}" '
                f'x2="{MARGIN_MM + w * 0.52:.2f}" y2="{base + 0.8:.2f}"/>'
                f'<line x1="{MARGIN_MM + w * 0.58 + 13:.2f}" y1="{base + 0.8:.2f}" '
                f'x2="{MARGIN_MM + w:.2f}" y2="{base + 0.8:.2f}"/></g>')
            y += HEADER_H_MM

    new_page()
    for idx, key in enumerate(patterns):
        title, build = PATTERNS[key]
        fig = build(w, s)
        need = TITLE_SIZE_MM + TITLE_GAP_MM + fig.height
        if y + need > ph - MARGIN_MM and y > MARGIN_MM + (HEADER_H_MM if header else 0):
            new_page()
        cur.append(_title(title, glyphs, MARGIN_MM, y, TITLE_SIZE_MM))
        y += TITLE_SIZE_MM + TITLE_GAP_MM
        cur.append(_block_svg(fig, MARGIN_MM, y, w, trace, f"half{idx}"))
        y += fig.height + BLOCK_GAP_MM

    out = []
    for body in pages:
        out.append(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{pw}mm" '
            f'height="{ph}mm" viewBox="0 0 {pw} {ph}">'
            f'<rect width="{pw}" height="{ph}" fill="#fff"/>' +
            "".join(body) + "</svg>")
    return out


def figure_bounds(key: str, w: float, s: float) -> tuple[float, float, float, float]:
    """測試用：圖案所有筆畫的外框 (minx, miny, maxx, maxy)，局部座標。"""
    fig = PATTERNS[key][1](w, s)
    xs = [x for st in fig.strokes for x, _ in st]
    ys = [y for st in fig.strokes for _, y in st]
    return min(xs), min(ys), max(xs), max(ys)
