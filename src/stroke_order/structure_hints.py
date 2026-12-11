"""結構要訣（v0.14.307 上線；評估見 ADR 2026-12-08_structure_hints）：從楷書筆畫資料自動算出可標在字上的寫字規律。

靈感來自坊間「硬筆行書結構」講解圖（多橫等距、撇低捺高、上下對正…），
但本模組只描述**本站標準楷書字形本身的幾何事實**——不判斷學生寫得對不對，
也不套用行書規則。只在算得有把握時回傳；沒把握就不標（寧缺勿錯）。

座標：與 IR 相同，2048 em、Y 朝下。輸入須是已 classify_character 的 Character。

三種要訣：
  equal_horizontals  多橫等距（≥3 條橫畫上下疊放、間距相近）
  pie_na             撇捺關係（一對主撇、主捺的收筆高低：撇低捺高／撇高捺低／齊平）
  center_vertical    中豎對正（一條長豎落在字的中線上）
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .ir import EM_SIZE, Character, Stroke

KIND_SHU, KIND_HENG, KIND_PIE, KIND_NA = 1, 2, 7, 8

# ---- 門檻（2048 em 單位；評估雛形，數值待驗證後再定案） --------------------
H_OVERLAP_MIN = 0.5          # 兩橫水平重疊 ≥ 較短者的 50% 才算「疊在同一欄」
H_MAX_DY = 640               # 相鄰兩橫最大垂直距離
H_MIN_GAP = 110              # 間距太小（筆畫黏在一起）不標
H_GAP_RATIO = 1.35           # 最大間距 / 最小間距 ≤ 此值 → 等距
H_PARALLEL_DEG = 6.0         # 斜度差 ≤ 此值 → 並且平行
PN_MIN_LEN_PIE = 600         # 主撇最短長度
PN_MIN_LEN_NA = 950          # 主捺最短長度：真捺 ≥1100（人大文本），被分成「捺」的長點／辶平捺 ≤850（不只於還）
PN_START_NEAR = 0.30         # 撇捺「起於同處」：捺起筆離撇（或撇起筆離捺起筆）≤ 30% em
PN_LEVEL_TOL = 80            # 收筆高低差 ≤ 此值 → 齊平
CV_MIN_LEN_RATIO = 0.55      # 長豎 ≥ 字高的 55%
CV_CENTER_TOL = 0.06         # 距字中線 ≤ 6% em → 對正
CV_DOMINANCE = 1.3           # 要比第二長的豎長 30% 以上（排除左右結構的 個、所）
# 左右結構／半包圍的字沒有「整字中軸」：IDS 最外層是這些運算子就不標中豎
CV_EXCLUDE_IDS = set("⿰⿲⿺⿸⿹")
CV_CROSS_HALF = 0.12         # 至少一條橫畫跨過主豎、兩側各伸出 ≥12% em（排除只屬於單邊部件的豎：就、明、進）


@dataclass
class Hint:
    kind: str                      # equal_horizontals | pie_na | center_vertical
    label: str                     # 要訣文字（台灣用字）
    lines: list = field(default_factory=list)    # [(x1,y1,x2,y2)] 虛線
    circles: list = field(default_factory=list)  # [(cx,cy,r)] 間距圓
    strokes: list = field(default_factory=list)  # 相關筆畫序號（0-based）

    def to_dict(self) -> dict:
        r = lambda v: round(v, 1)
        return {
            "kind": self.kind, "label": self.label,
            "lines": [[r(a) for a in ln] for ln in self.lines],
            "circles": [[r(a) for a in c] for c in self.circles],
            "strokes": list(self.strokes),
        }


# ---------------------------------------------------------------------------
def _pts(s: Stroke):
    return s.smoothed_track or s.raw_track


def _length(s: Stroke) -> float:
    p = _pts(s)
    return sum(math.hypot(b.x - a.x, b.y - a.y) for a, b in zip(p, p[1:]))


def _glyph_bbox(c: Character):
    xs = [p.x for s in c.strokes for p in _pts(s)]
    ys = [p.y for s in c.strokes for p in _pts(s)]
    return min(xs), min(ys), max(xs), max(ys)


def _heng_info(s: Stroke):
    p = _pts(s)
    x0, x1 = min(q.x for q in p), max(q.x for q in p)
    a, b = p[0], p[-1]
    ymid = (a.y + b.y) / 2
    ang = math.degrees(math.atan2(b.y - a.y, (b.x - a.x) or 1e-6))
    return {"s": s, "x0": x0, "x1": x1, "y": ymid, "ang": ang, "a": a, "b": b}


def _overlap(h1, h2) -> float:
    inter = min(h1["x1"], h2["x1"]) - max(h1["x0"], h2["x0"])
    shorter = min(h1["x1"] - h1["x0"], h2["x1"] - h2["x0"]) or 1
    return inter / shorter


# ---------------------------------------------------------------------------
def equal_horizontals(c: Character) -> list[Hint]:
    hs = [_heng_info(s) for s in c.strokes if s.kind_code == KIND_HENG]
    if len(hs) < 3:
        return []
    hs.sort(key=lambda h: h["y"])
    # 由上往下串：相鄰（垂直最近、水平重疊）就同組
    groups, used = [], set()
    for i, h in enumerate(hs):
        if i in used:
            continue
        grp, last = [h], h
        used.add(i)
        for j in range(i + 1, len(hs)):
            if j in used:
                continue
            nxt = hs[j]
            if nxt["y"] - last["y"] > H_MAX_DY:
                break
            if _overlap(last, nxt) >= H_OVERLAP_MIN:
                grp.append(nxt)
                used.add(j)
                last = nxt
        if len(grp) >= 3:
            groups.append(grp)
    out = []
    for grp in groups:
        gaps = [b["y"] - a["y"] for a, b in zip(grp, grp[1:])]
        if min(gaps) < H_MIN_GAP or max(gaps) / min(gaps) > H_GAP_RATIO:
            continue
        angs = [g["ang"] for g in grp]
        parallel = max(angs) - min(angs) <= H_PARALLEL_DEG
        label = "多橫等距，並且平行" if parallel else "多橫等距"
        # 圓圈欄放在最右端外側；但不得超出字框（王、三的橫畫幾乎頂到邊）
        rmax = max(b["y"] - a["y"] for a, b in zip(grp, grp[1:])) * 0.42
        right = min(max(g["x1"] for g in grp) + 70, EM_SIZE - rmax - 24)
        hint = Hint("equal_horizontals", label,
                    strokes=[g["s"].index for g in grp])
        for g in grp:
            a, b = g["a"], g["b"]
            # 沿原斜度往右延伸到圓圈欄
            k = (b.y - a.y) / ((b.x - a.x) or 1e-6)
            xe = min(right + 60, EM_SIZE - 8)
            hint.lines.append((a.x - 40, a.y - 40 * k, xe, b.y + (xe - b.x) * k))
        for a, b in zip(grp, grp[1:]):
            gap = b["y"] - a["y"]
            hint.circles.append((right, (a["y"] + b["y"]) / 2, gap * 0.42))
        out.append(hint)
    return out


def pie_na(c: Character) -> list[Hint]:
    pies = [s for s in c.strokes if s.kind_code == KIND_PIE and _length(s) >= PN_MIN_LEN_PIE]
    nas = [s for s in c.strokes if s.kind_code == KIND_NA and _length(s) >= PN_MIN_LEN_NA]
    near = PN_START_NEAR * EM_SIZE
    best = None
    for p in pies:
        pe = _pts(p)[-1]
        for n in nas:
            ne = _pts(n)[-1]
            if pe.x >= ne.x:          # 撇收筆要在捺收筆左邊
                continue
            # 兩筆要互相「撐開」：垂直範圍有重疊
            py = (min(q.y for q in _pts(p)), max(q.y for q in _pts(p)))
            ny = (min(q.y for q in _pts(n)), max(q.y for q in _pts(n)))
            if min(py[1], ny[1]) - max(py[0], ny[0]) <= 0:
                continue
            # 真正的「一撇一捺」會從同一處展開（人、大、木、夂）：捺起筆貼著
            # 撇，或兩筆起筆相近。辶的平捺、底下的點都不算。
            ns, ps = _pts(n)[0], _pts(p)[0]
            d_on_pie = min(math.hypot(ns.x - q.x, ns.y - q.y) for q in _pts(p))
            d_starts = math.hypot(ns.x - ps.x, ns.y - ps.y)
            if min(d_on_pie, d_starts) > near:
                continue
            score = _length(p) + _length(n)
            if best is None or score > best[0]:
                best = (score, p, n)
    if best is None:
        return []
    _, p, n = best
    pe, ne = _pts(p)[-1], _pts(n)[-1]
    dy = pe.y - ne.y                   # Y 朝下：正值＝撇收筆較低
    if dy > PN_LEVEL_TOL:
        label = "撇低捺高"
    elif dy < -PN_LEVEL_TOL:
        label = "撇高捺低"
    else:
        label = "撇捺齊平"
    ext = 0.12
    vx, vy = ne.x - pe.x, ne.y - pe.y
    line = (pe.x - vx * ext, pe.y - vy * ext, ne.x + vx * ext, ne.y + vy * ext)
    return [Hint("pie_na", label, lines=[line], strokes=[p.index, n.index])]


def _ids(ch: str) -> str:
    """字的 CHISE IDS；查不到回字本身。"""
    try:
        from .components import default_ids_map
        return default_ids_map().get(ch, ch) or ch
    except Exception:          # 資料缺失不該讓要訣整個失敗
        return ch


def _ids_top(ch: str) -> str:
    """字的 IDS 最外層運算子（CHISE）；獨體字或查不到回空字串。"""
    ids = _ids(ch)
    return ids[0] if ids and "\u2ff0" <= ids[0] <= "\u2fff" else ""


def center_vertical(c: Character) -> list[Hint]:
    if _ids_top(c.char) in CV_EXCLUDE_IDS:
        return []
    x0, y0, x1, y1 = _glyph_bbox(c)
    height = (y1 - y0) or 1
    cx = (x0 + x1) / 2
    cands = []
    for s in c.strokes:
        if s.kind_code != KIND_SHU:
            continue
        p = _pts(s)
        vlen = max(q.y for q in p) - min(q.y for q in p)
        xm = sum(q.x for q in p) / len(p)
        if vlen >= CV_MIN_LEN_RATIO * height and abs(xm - cx) <= CV_CENTER_TOL * EM_SIZE:
            cands.append((vlen, s, xm))
    if not cands:
        return []
    cands.sort(key=lambda t: t[0], reverse=True)
    vlen, s, xm = cands[0]
    # 主豎必須是唯一的主軸：字裡其他長豎（不限是否居中）都要明顯比它短
    others = []
    for t in c.strokes:
        if t is s or t.kind_code != KIND_SHU:
            continue
        q = _pts(t)
        others.append(max(v.y for v in q) - min(v.y for v in q))
    if others and vlen < CV_DOMINANCE * max(others):
        return []
    # 「中豎」要被橫畫貫穿（王、生、年、來、中）；左右結構裡單邊部件的豎，
    # 橫畫只在它的一側（月、隹、京）——那不是整個字的中軸。
    sp = _pts(s)
    sy0, sy1 = min(q.y for q in sp), max(q.y for q in sp)
    half = CV_CROSS_HALF * EM_SIZE
    crossed = False
    for t in c.strokes:
        if t is s or t.kind_code not in (KIND_HENG, 5):
            continue
        q = _pts(t)
        tx0, tx1 = min(v.x for v in q), max(v.x for v in q)
        ty = q[0].y
        if tx0 <= xm - half and tx1 >= xm + half and sy0 - 40 <= ty <= sy1 + 40:
            crossed = True
            break
    if not crossed:
        return []
    return [Hint("center_vertical", "中豎對正", lines=[(xm, y0 - 60, xm, y1 + 60)],
                 strokes=[s.index])]


def structure_hints(c: Character) -> list[Hint]:
    """回傳本字算得有把握的結構要訣（可能是空串列）。"""
    if not c.strokes:
        return []
    return equal_horizontals(c) + pie_na(c) + center_vertical(c)


def hints_payload(c: Character) -> dict:
    """API 回傳格式。座標：2048 em、Y 朝下（前端 overlay 用 viewBox 0 0 2048 2048）。

    supported=False：這個字的字形來源沒有筆畫分類（例如只有外框的教育部楷書
    檔、使用者自造字），算不了要訣——前端照實說「這個字不支援」，不是「沒有要訣」。
    labels：去重後的要訣文字（同一字兩組多橫等距只列一次）。
    radicals：偏旁要訣（v0.14.308，查表、不靠筆畫分類，所以 supported=False 也照給）。
    """
    from .radical_tips import radical_tips_for
    supported = any(s.kind_code for s in c.strokes)
    hints = structure_hints(c) if supported else []
    # 同一種要訣只列一句：多組多橫等距時，全部平行才說「並且平行」（現＝王＋見）
    labels = []
    eh = [h for h in hints if h.kind == "equal_horizontals"]
    for h in hints:
        if h.kind == "equal_horizontals":
            if h is eh[0]:
                labels.append("多橫等距，並且平行"
                              if all("平行" in x.label for x in eh) else "多橫等距")
        elif h.label not in labels:
            labels.append(h.label)
    return {"char": c.char, "frame": "em2048-ydown", "supported": supported,
            "labels": labels, "hints": [h.to_dict() for h in hints],
            "radicals": [t.to_dict() for t in radical_tips_for(_ids(c.char), char=c.char)]}
