"""v0.14.310 控筆練習紙：圖案幾何、描寫模式、分頁、API。"""
from __future__ import annotations

import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from stroke_order.exporters.penctrl import (
    MARGIN_MM, PATTERNS, SPACINGS_MM, figure_bounds, label_text,
    render_penctrl_pages, _half_split,
)
from stroke_order.web.server import create_app

ALL = list(PATTERNS)


@pytest.fixture(scope="module")
def client():
    return TestClient(create_app())


@pytest.mark.parametrize("key", ALL)
@pytest.mark.parametrize("s", SPACINGS_MM)
def test_every_pattern_stays_inside_content_box(key, s):
    w = 210 - 2 * MARGIN_MM
    fig = PATTERNS[key][1](w, s)
    minx, miny, maxx, maxy = figure_bounds(key, w, s)
    assert minx >= -0.01 and maxx <= w + 0.01, (key, s, minx, maxx)
    assert miny >= -0.01 and maxy <= fig.height + 0.01, (key, s, miny, maxy)
    assert fig.strokes and all(len(st) >= 2 for st in fig.strokes)
    assert fig.height <= 297 - 2 * MARGIN_MM - 30   # 任一圖案都放得進一頁


def test_spacing_changes_geometry():
    a = PATTERNS["hline"][1](186, 8)
    b = PATTERNS["hline"][1](186, 15)
    assert b.height > a.height
    assert len(PATTERNS["vline"][1](186, 8).strokes) > len(PATTERNS["vline"][1](186, 15).strokes)


def test_half_split_no_half_spiral():
    w = 186
    fig = PATTERNS["spiral"][1](w, 10)
    full, clip = _half_split(fig, w)
    assert len(full) == 1 and not clip          # 第一個螺旋整個描，其餘留白
    fig = PATTERNS["hline"][1](w, 10)
    full, clip = _half_split(fig, w)
    assert not full and len(clip) == 6          # 橫線裁到中線


def _polylines(svg):
    return svg.count("<polyline")


def test_trace_modes():
    full = render_penctrl_pages(["grid"], trace="full")[0]
    half = render_penctrl_pages(["grid"], trace="half")[0]
    start = render_penctrl_pages(["grid"], trace="start")[0]
    assert _polylines(full) > _polylines(half) > 0
    assert _polylines(start) == 0
    assert "clip-path" in half and "clip-path" not in full
    # 起筆點三種模式都一樣多
    assert full.count("<circle") == half.count("<circle") == start.count("<circle") > 0


def test_pagination_and_page_size():
    pages = render_penctrl_pages(ALL, spacing_mm=15)
    assert len(pages) >= 3
    one = render_penctrl_pages(["hline"])
    assert len(one) == 1
    assert 'width="210.0mm"' in one[0] and 'viewBox="0 0 210.0 297.0"' in one[0]
    a5 = render_penctrl_pages(["hline"], paper_mm=(148.0, 210.0))[0]
    assert 'width="148.0mm"' in a5


def test_header_and_labels_use_glyph_paths_not_text():
    svg = render_penctrl_pages(["wave"], header=True)[0]
    assert "<text" not in svg                       # §5bv 不用 <text>
    assert svg.count("<line") == 2                   # 姓名、日期底線
    assert render_penctrl_pages(["wave"], header=False)[0].count("<line") == 0
    assert label_text(True, ["hline", "turn"]) == "橫線轉折姓名日期"


def test_bad_input_raises():
    with pytest.raises(ValueError):
        render_penctrl_pages([])
    with pytest.raises(ValueError):
        render_penctrl_pages(["nope"])
    with pytest.raises(ValueError):
        render_penctrl_pages(["hline"], trace="x")


def test_api_svg_zip_pdf(client):
    r = client.get("/api/penctrl?patterns=hline")
    assert r.status_code == 200 and r.headers["content-type"].startswith("image/svg+xml")
    assert r.headers["x-stroke-order-pages"] == "1"
    assert "stroke-order-export" in r.text            # 信封
    r = client.get("/api/penctrl?patterns=" + ",".join(ALL))
    assert r.headers["content-type"] == "application/zip"
    assert int(r.headers["x-stroke-order-pages"]) >= 2
    r = client.get("/api/penctrl?patterns=hline,grid&format=pdf&download=true")
    assert r.status_code == 200 and r.content[:4] == b"%PDF"
    assert "attachment" in r.headers["content-disposition"]
    r = client.get("/api/penctrl?patterns=hline&format=png&dpi=96")
    assert r.content[:4] == b"\x89PNG"


@pytest.mark.parametrize("q", [
    "patterns=evil", "patterns=", "patterns=hline&spacing=9",
    "patterns=hline&trace=x", "patterns=hline&paper=b5",
])
def test_api_rejects_bad_params(client, q):
    assert client.get("/api/penctrl?" + q).status_code == 422


def test_js_pattern_list_matches_server():
    js = (Path(__file__).resolve().parent.parent / "src" / "stroke_order" / "web"
          / "static" / "teacher" / "penctrl.mjs").read_text(encoding="utf-8")
    pairs = re.findall(r"\['(\w+)', '([^']+)'\]", js.split("PENCTRL_SPACINGS")[0])
    assert pairs == [(k, PATTERNS[k][0]) for k in PATTERNS]
