"""v0.14.307 結構要訣評估工具（ADR 2026-12-08_structure_hints）：跑國小常用字頻表前 N 字。"""
import json, sys, collections
from fastapi.testclient import TestClient
from stroke_order.web.server import create_app
from stroke_order.web.char_pipeline import _load
from stroke_order.structure_hints import structure_hints

# 用法：python scripts/eval_structure_hints.py <輸出資料夾> <字數>
# 產出 sheet.html（字形＋要訣標註對照表，人工目視判準確率）與 hints.json。
OUT = sys.argv[1]; N = int(sys.argv[2])
chars = TestClient(create_app()).get('/api/coverset/moe_elementary_5021').json()['chars'][:N]

def path_d(s):
    d = []
    for c in s.outline:
        t = c.get('type')
        if t in ('M', 'L'): d.append(f"{t}{c['x']} {c['y']}")
        elif t == 'Q': d.append(f"Q{c['begin']['x']} {c['begin']['y']} {c['end']['x']} {c['end']['y']}")
        elif t == 'C': d.append(f"C{c['begin']['x']} {c['begin']['y']} {c['mid']['x']} {c['mid']['y']} {c['end']['x']} {c['end']['y']}")
    return ' '.join(d) + ' Z'

COL = {'equal_horizontals': '#1f4e9c', 'pie_na': '#b0411f', 'center_vertical': '#2f6b4f'}
stats = collections.Counter(); per = {}; cells = []; miss = 0
for ch in chars:
    try:
        c, _, _ = _load(ch, 'auto', 'animation')
    except Exception:
        miss += 1; continue
    hs = structure_hints(c)
    per[ch] = [h.to_dict() for h in hs]
    for h in hs: stats[h.kind] += 1; stats[h.label] += 1
    if not hs: stats['(none)'] += 1
    g = ''.join(f'<path d="{path_d(s)}" fill="#222"/>' for s in c.strokes)
    o = ''
    for h in hs:
        col = COL[h.kind]
        for x1,y1,x2,y2 in h.lines:
            o += f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{col}" stroke-width="14" stroke-dasharray="50 34"/>'
        for cx,cy,r in h.circles:
            o += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="none" stroke="{col}" stroke-width="12"/>'
    labels = ' / '.join(h.label for h in hs) or '—'
    cells.append(f'<div class="c"><svg viewBox="-150 -150 2348 2348">{g}{o}</svg><div class="l">{ch}：{labels}</div></div>')
html = '<html><meta charset="utf-8"><style>body{margin:0;font:13px sans-serif;background:#f7f4ee}.g{display:grid;grid-template-columns:repeat(10,1fr);gap:4px;padding:6px}.c{background:#fff;border:1px solid #ddd}.c svg{width:100%;display:block}.l{padding:2px 4px;min-height:2.6em}</style><div class="g">' + ''.join(cells) + '</div></html>'
open(OUT + '/sheet.html', 'w').write(html)
json.dump(per, open(OUT + '/hints.json', 'w'), ensure_ascii=False)
print('chars', len(chars), 'missing', miss); print(dict(stats))
