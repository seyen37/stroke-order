"""v0.14.307——結構要訣（多橫等距／撇捺高低／中豎對正）。

評估（ADR 2026-12-08_structure_hints）：國小常用字頻表前 300 字，86 字有標、
目視錯 2 個。本檔把評估時抓到的誤判鎖成回歸：每個「不該標」的例子都對應
一條修過的規則。
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from stroke_order.web.char_pipeline import _load
from stroke_order.web.server import create_app
from stroke_order.structure_hints import hints_payload, structure_hints


def _kinds(ch):
    c, _, _ = _load(ch, "auto", "animation")
    return {h.kind: h for h in structure_hints(c)}


# ---- 該標的 ---------------------------------------------------------------

@pytest.mark.parametrize("ch", ["三", "王", "生", "年", "長"])
def test_equal_horizontals_found(ch):
    h = _kinds(ch)["equal_horizontals"]
    assert len(h.strokes) >= 3 and len(h.circles) == len(h.strokes) - 1
    assert h.label.startswith("多橫等距")


@pytest.mark.parametrize("ch,label", [
    # 註：「大」的長撇被筆畫分類器歸成「順彎」，所以大沒有撇捺要訣——
    # 這是分類器既有限制，刻意不放寬（放寬會讓誤判回流）。
    ("人", None), ("太", None), ("本", "撇低捺高"), ("各", "撇高捺低"),
    ("友", "撇高捺低"),
])
def test_pie_na_found(ch, label):
    h = _kinds(ch)["pie_na"]
    assert h.label in ("撇低捺高", "撇高捺低", "撇捺齊平")
    if label:
        assert h.label == label
    assert len(h.lines) == 1 and len(h.strokes) == 2


@pytest.mark.parametrize("ch", ["中", "王", "生", "果", "東", "書", "車", "平"])
def test_center_vertical_found(ch):
    assert "center_vertical" in _kinds(ch)


# ---- 評估時抓到的誤判：不該標 ---------------------------------------------

@pytest.mark.parametrize("ch", ["使", "就", "明", "個", "所", "進"])
def test_no_center_vertical_in_left_right_or_enclosure(ch):
    """⿰／⿺ 結構：長豎屬於單邊部件，不是整字中軸。"""
    assert "center_vertical" not in _kinds(ch)


@pytest.mark.parametrize("ch", ["不", "只", "小", "以", "還"])
def test_no_pie_na_for_dots_or_zou_na(ch):
    """被分類成「捺」的長點（不、只）與辶的平捺（還）不是一撇一捺。"""
    assert "pie_na" not in _kinds(ch)


# ---- API ------------------------------------------------------------------

@pytest.fixture(scope="module")
def client():
    return TestClient(create_app())


def test_api_shape(client):
    d = client.get("/api/structure-hints/王").json()
    assert d["char"] == "王" and d["frame"] == "em2048-ydown"
    assert d["supported"] is True
    assert d["labels"] == ["多橫等距，並且平行", "中豎對正"]
    for h in d["hints"]:
        assert set(h) == {"kind", "label", "lines", "circles", "strokes"}
        for ln in h["lines"]:
            assert len(ln) == 4


def test_api_labels_collapse_per_kind(client):
    """現＝王＋見兩組多橫：文字只列一句（不是兩句幾乎一樣的）。"""
    d = client.get("/api/structure-hints/現").json()
    assert sum(l.startswith("多橫等距") for l in d["labels"]) == 1
    assert len([h for h in d["hints"] if h["kind"] == "equal_horizontals"]) == 2


def test_api_none_is_empty_not_error(client):
    d = client.get("/api/structure-hints/明").json()
    assert d["supported"] is True and d["labels"] == [] and d["hints"] == []


def test_unclassified_source_reports_unsupported():
    """只有外框、沒有筆畫分類的字形來源：照實回 supported=False。"""
    c, _, _ = _load("王", "auto", "animation")
    for s in c.strokes:
        s.kind_code = 0
    d = hints_payload(c)
    assert d["supported"] is False and d["hints"] == []


def test_labels_are_traditional():
    import stroke_order.structure_hints as m
    src = open(m.__file__, encoding="utf-8").read()
    for simp in ("横", "竖", "撇低捺高并", "对正", "齐平"):
        assert simp not in src


@pytest.mark.parametrize("ch", ["王", "三", "正", "主"])
def test_marks_stay_inside_em_box(ch):
    """圓圈與虛線不得超出 2048 字框（米字格會把超出的部分裁掉）。"""
    c, _, _ = _load(ch, "auto", "animation")
    for h in structure_hints(c):
        for cx, cy, r in h.circles:
            assert 0 <= cx - r and cx + r <= 2048
        for x1, y1, x2, y2 in h.lines:
            if h.kind == "equal_horizontals":
                assert x2 <= 2048


# ---- v0.14.308 偏旁要訣（查表） -------------------------------------------
from stroke_order.radical_tips import RADICAL_TIPS, radical_tips_for, split_binary


def test_split_binary_nested_and_rejects():
    assert split_binary("⿰亻門") == ("⿰", "亻", "門")
    assert split_binary("⿱⿱一二心") == ("⿱", "⿱一二", "心")
    assert split_binary("⿲彳⿱山一攵") is None      # 三分結構不查
    assert split_binary("⿸广⿱廿又") == ("⿸", "广", "⿱廿又")
    assert split_binary("⿴囗玉") is None            # 全包圍不查
    assert split_binary("⿰亻") is None             # 殘缺 IDS
    assert split_binary("人") is None and split_binary("") is None


def test_lookup_by_position_and_status():
    assert [t.radical for t in radical_tips_for("⿰亻門")] == ["亻"]
    assert radical_tips_for("⿰阝昜")[0].tip.startswith("耳朵小")     # 左耳
    assert radical_tips_for("⿰者阝")[0].tip.startswith("耳朵大")     # 右耳
    assert radical_tips_for("⿰亻門") and not radical_tips_for("⿰門亻")  # 位置要對
    # ⺮ 的 IDS 別名 竹
    assert radical_tips_for("⿱竹寺")[0].radical == "⺮"


def test_table_hygiene():
    keys = [(t.pos, f) for t in RADICAL_TIPS for f in t.forms()]
    assert len(keys) == len(set(keys))
    for t in RADICAL_TIPS:
        assert t.pos in "LRTBF" and t.status in ("ok", "pending")
        assert 0 < len(t.tip) <= 14, t


def test_api_radicals_field(client):
    r = client.get("/api/structure-hints/們").json()
    assert r["radicals"] == [{"pos": "L", "pos_name": "左", "radical": "亻",
                              "tip": "撇短豎長，豎從撇中段起筆"}]
    assert client.get("/api/structure-hints/想").json()["radicals"][0]["radical"] == "心"
    assert client.get("/api/structure-hints/人").json()["radicals"] == []


def test_frame_and_exclude():
    # 半包圍只查外框；內部不查
    assert [t.radical for t in radical_tips_for("⿸广⿱廿又")] == ["广"]
    assert [t.radical for t in radical_tips_for("⿺走巳")] == ["走"]
    # 王＝⿱一土 拆得出土字底，但不是 → 排除；型才是
    assert radical_tips_for("⿱一土", char="王") == []
    assert radical_tips_for("⿱刑土", char="型")[0].radical == "土"


def test_api_frame_radical(client):
    r = client.get("/api/structure-hints/度").json()["radicals"]
    assert r == [{"pos": "F", "pos_name": "外框", "radical": "广",
                  "tip": "點靠右，橫短，撇要長"}]
    assert client.get("/api/structure-hints/王").json()["radicals"] == []
