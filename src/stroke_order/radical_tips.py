"""偏旁要訣（v0.14.308；v0.14.309 全表審過上線＋半包圍外框）：依 CHISE IDS 最外層結構查表，給出楷書偏旁的寫法要訣。

與 structure_hints 的幾何要訣互補：這裡不算任何座標，只看「這個字的左旁／右旁／
字頭／字底是哪個部件」，命中人工審過的表才顯示——所以沒有幾何誤判的風險，
風險在表的內容，因此每列都有 status：

  ok       已採用（畫面顯示）
  pending  待審（不顯示）：台灣教育部標準字寫法沒把握，或是建議新增、尚未決定收錄

表的審稿來源是 Sheets「偏旁要訣表（審稿）」；審完改這裡的 status / 文字即可。
處理 ⿰（左右）、⿱（上下），以及半包圍 ⿸⿹⿺ 的外框（位置 F，只查外框那一半）；
⿲⿳、全包圍不查。exclude：IDS 拆得出來、但其實不是這個偏旁的字（例：王＝⿱一土）。
"""
from __future__ import annotations

from dataclasses import dataclass

POS_NAME = {"L": "左", "R": "右", "T": "上", "B": "下", "F": "外框"}


@dataclass(frozen=True)
class RadicalTip:
    pos: str            # L / R / T / B / F（半包圍外框）
    radical: str        # 顯示用字形
    tip: str            # 畫面顯示要訣（≤14 字）
    status: str = "ok"
    aliases: tuple = ()  # IDS 裡可能出現的其他寫法
    exclude: str = ""    # 拆得出來但不是這個偏旁的字

    def forms(self):
        return (self.radical, *self.aliases)

    def to_dict(self) -> dict:
        return {"pos": self.pos, "pos_name": POS_NAME[self.pos],
                "radical": self.radical, "tip": self.tip}


P = "pending"
# 2026-12-11 使用者審過整張「偏旁要訣表（審稿）」：全部通過上線（第一批 37 列＋第二批 25 列）。
RADICAL_TIPS: tuple[RadicalTip, ...] = (
    # ---- 左旁 ----
    RadicalTip("L", "亻", "撇短豎長，豎從撇中段起筆"),
    RadicalTip("L", "氵", "三點成弧，挑畫指向右上"),
    RadicalTip("L", "言", "整體窄長，橫畫等距，口寫小"),
    RadicalTip("L", "糹", "上小下大，下方三點勻稱"),
    RadicalTip("L", "扌", "橫短豎鉤長，挑畫交在豎的中段"),
    RadicalTip("L", "木", "橫短豎長，捺變點，右側對齊"),
    RadicalTip("L", "口", "寫小、位置靠上"),
    RadicalTip("L", "阝", "耳朵小，豎用垂露"),
    RadicalTip("L", "女", "撇點角度大，橫變提、右不出頭"),
    RadicalTip("L", "彳", "兩撇上短下長，豎用垂露"),
    RadicalTip("L", "禾", "首撇短而平，捺變點，右側對齊"),
    RadicalTip("L", "忄", "左點低、右點高，豎直而長"),
    RadicalTip("L", "金", "上蓋寫窄，末橫變提，右側對齊"),
    RadicalTip("L", "土", "寫窄，末橫變提"),
    RadicalTip("L", "礻", "點居上，豎用垂露"),
    RadicalTip("L", "衤", "比礻多一點，右側對齊"),
    RadicalTip("L", "日", "寫窄寫小、靠上，橫畫等距"),
    RadicalTip("L", "王", "三橫等距，末橫變提"),
    RadicalTip("L", "方", "點靠右，橫抗肩，撇直"),
    RadicalTip("L", "月", "兩橫靠上，整體窄長"),
    RadicalTip("L", "𧾷", "整體窄，口寫小，末橫變提"),
    RadicalTip("L", "車", "寫窄，末橫變提，豎畫直"),
    RadicalTip("L", "犭", "中間彎鉤長，兩撇短"),
    RadicalTip("L", "目", "窄長，內部橫畫等距"),
    RadicalTip("L", "米", "橫往左伸，右側對齊，豎用垂露"),
    RadicalTip("L", "石", "位置居上，整體稍窄"),
    RadicalTip("L", "耳", "橫畫等距，右不出頭，提往左伸"),
    RadicalTip("L", "舟", "形窄長，右側不出頭"),
    RadicalTip("L", "火", "撇指向左，注意筆順"),
    RadicalTip("L", "冫", "提畫指向上點末端"),
    RadicalTip("L", "酉", "橫畫等距，底部稍低"),
    RadicalTip("L", "歹", "撇短，短橫抗肩，整體稍窄"),
    RadicalTip("L", "貝", "寫成長形，整體窄"),
    # ---- 右旁 ----
    RadicalTip("R", "頁", "整體窄長，橫畫等距"),
    RadicalTip("R", "刂", "短豎靠上，豎鉤直且長"),
    RadicalTip("R", "攵", "首撇短，橫向右上，捺要舒展"),
    RadicalTip("R", "隹", "四橫等距，左豎直長"),
    RadicalTip("R", "阝", "耳朵大，豎用懸針"),
    RadicalTip("R", "力", "撇要長、向左下伸"),
    RadicalTip("R", "殳", "左收右放，捺要伸展"),
    RadicalTip("R", "彡", "三撇方向不同，右側對齊"),
    RadicalTip("R", "卩", "位置下落，豎用懸針"),
    # ---- 字頭 ----
    RadicalTip("T", "宀", "寶蓋要寬，蓋住下方"),
    RadicalTip("T", "艹", "寫扁、左右對稱"),
    RadicalTip("T", "⺮", "左小右大、寫扁", aliases=("竹",)),
    RadicalTip("T", "雨", "寫扁寬，四點要小"),
    RadicalTip("T", "亠", "點居中，橫要長"),
    RadicalTip("T", "口", "寫扁寬"),
    RadicalTip("T", "罒", "上寬下窄，整體要扁"),
    RadicalTip("T", "人", "撇低捺高，頂端留頭"),
    RadicalTip("T", "山", "寫扁寬，兩豎微內收"),
    # ---- 字底 ----
    RadicalTip("B", "心", "寫扁，臥鉤托住上方"),
    RadicalTip("B", "灬", "四點排開，兩端略大"),
    RadicalTip("B", "口", "上寬下窄，寫扁"),
    RadicalTip("B", "土", "寫扁，底橫最長", exclude="王主"),
    RadicalTip("B", "木", "出頭短，撇捺伸展"),
    RadicalTip("B", "日", "橫畫等距，底橫最低"),
    RadicalTip("B", "皿", "寫扁寬，底橫長略上拱"),
    RadicalTip("B", "衣", "撇低捺稍高，點稍偏右"),
    # ---- 半包圍外框 ----
    RadicalTip("F", "广", "點靠右，橫短，撇要長"),
    RadicalTip("F", "尸", "頭寫小，撇要長"),
    RadicalTip("F", "走", "伸左縮右，捺畫托住右上"),
)

_INDEX: dict[tuple[str, str], RadicalTip] = {}
for _t in RADICAL_TIPS:
    for _f in _t.forms():
        _INDEX[(_t.pos, _f)] = _t


def _is_op(ch: str) -> bool:
    return "⿰" <= ch <= "⿿"


def _take(s: str, i: int) -> int:
    """回傳從 s[i] 開始的一個完整 IDS 運算元的結束位置。"""
    if i >= len(s):
        return i
    if _is_op(s[i]):
        n = 3 if s[i] in "⿲⿳" else 2
        j = i + 1
        for _ in range(n):
            j = _take(s, j)
        return j
    return i + 1


_BINARY_OPS = "⿰⿱⿸⿹⿺"


def split_binary(ids: str):
    """⿰⿱⿸⿹⿺ 開頭的 IDS → (op, 前運算元, 後運算元)；其他回 None。"""
    if not ids or len(ids) < 3 or ids[0] not in _BINARY_OPS:
        return None
    a = _take(ids, 1)
    b = _take(ids, a)
    if b != len(ids):
        return None
    return ids[0], ids[1:a], ids[a:b]


def radical_tips_for(ids: str | None, include_pending: bool = False,
                     char: str = "") -> list[RadicalTip]:
    parts = split_binary(ids or "")
    if not parts:
        return []
    op, a, b = parts
    if op == "⿰":
        keys = [("L", a), ("R", b)]
    elif op == "⿱":
        keys = [("T", a), ("B", b)]
    else:                      # 半包圍：只查外框
        keys = [("F", a)]
    out = []
    for k in keys:
        t = _INDEX.get(k)
        if t and char and char in t.exclude:
            continue
        if t and (include_pending or t.status == "ok"):
            out.append(t)
    return out
