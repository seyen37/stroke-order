// ======================================================================
// teacher/hintctl.mjs — 結構要訣開關（v0.14.307；偏旁要訣 v0.14.308；/class、/teach 共用）
//
// 按鈕 aria-pressed 切換；開著時每換一個字就向 /api/structure-hints 取
// （分頁內快取），交給 StrokePlayer 畫 overlay，要訣文字列在下方。
// 預設關閉：要訣是輔助，不該在老師沒要求時蓋在字上。
// ======================================================================
import { esc } from './dictcard.mjs?v=__V__';

const POS_LABEL = { L: '左旁', R: '右旁', T: '字頭', B: '字底', F: '外框' };

/** 偏旁要訣（v0.14.308；查表，與筆畫分類無關）。 */
function radicalBadges(payload) {
  return (payload.radicals || []).map(r =>
    `<span class="t-badge hint-radical">${esc(r.radical)}（${POS_LABEL[r.pos] || ''}）${esc(r.tip)}</span>`);
}

/** 要訣文字列（純函式，node 測試）。 */
export function hintLabelsHtml(payload) {
  if (!payload) return '';
  const rad = radicalBadges(payload);
  if (payload.supported === false) {
    const note = '<span class="hint-none">這個字的字形資料不支援結構要訣。</span>';
    return rad.length ? [...rad, note].join(' ') : note;
  }
  const geo = (payload.labels || []).map(l => `<span class="t-badge">${esc(l)}</span>`);
  if (!geo.length && !rad.length) {
    return '<span class="hint-none">這個字沒有算得有把握的要訣（寧可不標，也不標錯）。</span>';
  }
  return [...geo, ...rad].join(' ');
}

export function createHintToggle({ button, labelsEl, player }) {
  const cache = new Map();
  let on = false, ch = '', seq = 0;

  async function fetchHints(c) {
    if (cache.has(c)) return cache.get(c);
    const r = await fetch('/api/structure-hints/' + encodeURIComponent(c));
    const v = r.ok ? await r.json() : { supported: false, labels: [], hints: [] };
    cache.set(c, v);
    return v;
  }

  async function refresh() {
    player.showHints(on);
    labelsEl.hidden = !on;
    if (!on || !ch) { labelsEl.innerHTML = ''; return; }
    const my = ++seq, c = ch;
    labelsEl.textContent = '計算中…';
    try {
      const p = await fetchHints(c);
      if (my !== seq) return;               // 期間又換字了
      player.setHints(p.hints);
      labelsEl.innerHTML = hintLabelsHtml(p);
    } catch (e) {
      if (my === seq) labelsEl.textContent = '要訣載入失敗';
    }
  }

  button.addEventListener('click', () => {
    on = button.getAttribute('aria-pressed') !== 'true';
    button.setAttribute('aria-pressed', String(on));
    refresh();
  });

  return {
    /** 播放器換字（player.load 之後）呼叫。 */
    setChar(c) { ch = c || ''; refresh(); },
    toggle() { button.click(); },
  };
}
