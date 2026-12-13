// teacher/penctrl.mjs — 控筆練習紙（v0.14.310；/teach 用）
// 純函式（node 測試）：圖案清單與 API 網址。

/** 介面順序＝伺服器 PATTERNS 順序（pytest 另鎖 parity）。 */
export const PENCTRL_PATTERNS = [
  ['hline', '橫線'], ['vline', '豎線'], ['grid', '交叉格'], ['steps', '長短漸變'],
  ['spiral', '圓圈'], ['wave', '波浪'], ['spring', '彈簧圈'], ['turn', '轉折'],
];
export const PENCTRL_SPACINGS = [8, 10, 12, 15];
export const PENCTRL_TRACES = [['half', '描左半，右半自己寫'], ['full', '全部描'], ['start', '只留起筆點']];

/** 依選項組 /api/penctrl 網址；未知圖案丟掉，沒有圖案回 null。 */
export function penctrlUrl({ patterns = [], spacing = 10, trace = 'half', header = true,
                             format = 'pdf', download = false } = {}) {
  const known = new Set(PENCTRL_PATTERNS.map(([k]) => k));
  const keys = [...new Set(patterns)].filter(k => known.has(k));
  if (!keys.length) return null;
  const p = new URLSearchParams();
  p.set('patterns', keys.join(','));
  p.set('spacing', String(PENCTRL_SPACINGS.includes(+spacing) ? +spacing : 10));
  p.set('trace', PENCTRL_TRACES.some(([k]) => k === trace) ? trace : 'half');
  p.set('header', header ? 'true' : 'false');
  p.set('format', format === 'svg' ? 'svg' : 'pdf');
  if (download) p.set('download', 'true');
  return '/api/penctrl?' + p.toString();
}
