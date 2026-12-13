// v0.14.310 控筆練習紙前端模組（teacher/penctrl.mjs）
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { PENCTRL_PATTERNS, penctrlUrl } from '../src/stroke_order/web/static/teacher/penctrl.mjs';

test('penctrlUrl：參數、去重保序、未知圖案丟棄、非法值退預設、空則 null', () => {
  const u = new URL('http://x' + penctrlUrl({ patterns: ['grid', 'hline', 'grid', 'evil'],
    spacing: 12, trace: 'full', header: false, download: true }));
  assert.equal(u.pathname, '/api/penctrl');
  assert.equal(u.searchParams.get('patterns'), 'grid,hline');
  assert.equal(u.searchParams.get('spacing'), '12');
  assert.equal(u.searchParams.get('trace'), 'full');
  assert.equal(u.searchParams.get('header'), 'false');
  assert.equal(u.searchParams.get('format'), 'pdf');
  assert.equal(u.searchParams.get('download'), 'true');
  const d = new URL('http://x' + penctrlUrl({ patterns: ['wave'], spacing: 9, trace: 'x' }));
  assert.equal(d.searchParams.get('spacing'), '10');
  assert.equal(d.searchParams.get('trace'), 'half');
  assert.equal(d.searchParams.get('download'), null);
  assert.equal(penctrlUrl({ patterns: [] }), null);
  assert.equal(penctrlUrl({ patterns: ['evil'] }), null);
  assert.equal(PENCTRL_PATTERNS.length, 8);
});
