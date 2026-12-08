# DESIGN.md — stroke-order 設計真理源

> 本檔是 stroke-order 全站 UI 的**單一設計事實源**（格式參照
> VoltAgent/awesome-design-md 慣例）。任何 AI 或人類要寫/改前端介面，
> **先讀本檔再動手**；與本檔衝突的產出視為缺陷。
> 內容萃取自 2026-07 UX 稽核弧（5fp~5fu）實戰定案——不是願望清單，
> 是已上線並有測試鎖著的既有語言。
> 同步鎖：`tests/test_design_md.py` 會比對本檔色碼與實際 CSS——
> **改 token 時文件與程式碼要同一批改**，否則紅燈。

---

## 1. 視覺氣質（Visual Theme）

**「安靜的紙，清楚的墨。」** 這是給老師與學生用的書法/字帖工具站：

- 介面是「紙」：淺灰紙面、白色卡片、細邊框、幾乎無陰影——UI chrome
  退位，讓使用者產生的**字帖/SVG 預覽（墨）成為畫面主角**。
- 工具型資訊密度：設定項多但以卡片分區、`<details>` 收合進階項收納；
  不追求留白極簡，追求「找得到、看得懂」。
- 樸素勝於華麗：無漸層、無大圓角、無裝飾動畫；hover 只做輕微變暗、
  互動回饋靠明確的文字狀態（「✓ 完成」「產生中…」）。
- 語言：繁體中文（台灣用語）；emoji 僅作功能圖示（🚨/⚑/📌/↓），
  不作裝飾。

## 2. 色彩語意（Color Palette & Roles）

**鐵則：藍＝主要動作；紅＝破壞性專用。**（5fq 定案）
紅色按鈕永遠不是「送出」；主要動作永遠不是紅色。
**適用範圍：主工作頁**（字帖/手寫/分享庫/卡片/經文/立體字…）。教師
面向頁另有第二套主題、語意不同——見 **§10 教師主題**；兩套不混用。

同一套色值在各頁面作用域各有前綴或同名定義（主頁 `--*`／筆順練習
`--hw-*`／分享庫 `--gl-*`／卡片・經文編輯・立體字直用 `--primary`）——
**同義異名、值必須鎖同**（5gd 起主要動作藍共六處同值）：

| 角色 | Token | 色值 | 定義處 |
|---|---|---|---|
| 紙面背景 | `--bg` | `#fafafa` | `src/stroke_order/web/static/index.html` |
| 卡片表面 | `--surface` | `#fff` | `src/stroke_order/web/static/index.html` |
| 墨（主文字） | `--fg` | `#222` | `src/stroke_order/web/static/index.html` |
| 輔助文字 | `--muted` | `#666` | `src/stroke_order/web/static/index.html` |
| 邊線（主頁） | `--border` | `#ddd` | `src/stroke_order/web/static/index.html` |
| **主要動作藍** | `--primary` | `#2c5cb8` | `src/stroke_order/web/static/index.html` |
| 主要動作字色 | `--primary-ink` | `#fff` | `src/stroke_order/web/static/index.html` |
| **破壞性紅** | `--accent` | `#c33` | `src/stroke_order/web/static/index.html` |
| 鍵盤焦點圈 | `--focus` | `#7aa7ff` | `src/stroke_order/web/static/index.html` |
| 資訊提示框底 | `--info-bg` | `#f0f7ff` | `src/stroke_order/web/static/index.html` |
| 資訊提示框字 | `--info-fg` | `#235` | `src/stroke_order/web/static/index.html` |
| 主要動作藍（手寫） | `--hw-accent` | `#2c5cb8` | `src/stroke_order/web/static/handwriting/handwriting.css` |
| 邊線（手寫/分享庫） | `--hw-line` | `#e0e0e0` | `src/stroke_order/web/static/handwriting/handwriting.css` |
| 主要動作藍（分享庫） | `--gl-accent` | `#2c5cb8` | `src/stroke_order/web/static/gallery/gallery.css` |
| 主要動作藍（卡片） | `--primary` | `#2c5cb8` | `src/stroke_order/web/static/card.html` |
| 主要動作藍（經文編輯） | `--primary` | `#2c5cb8` | `src/stroke_order/web/static/sutra-editor.html` |
| 主要動作藍（立體字） | `--primary` | `#2c5cb8` | `src/stroke_order/web/static/popup.html` |
| 破壞性紅（分享庫） | `--gl-danger` | `#c33` | `src/stroke_order/web/static/gallery/gallery.css` |
| 資訊底/字/框 | `--gl-info-bg` 等 | `#e8f3ff` / `#1a4480` / `#b3d4f5` | `src/stroke_order/web/static/gallery/gallery.css` |
| 警示底/字 | `--gl-warn-bg` 等 | `#fff8e0` / `#704000` | `src/stroke_order/web/static/gallery/gallery.css` |
| 成功綠 | `--gl-success` | `#1d6b3a` | `src/stroke_order/web/static/gallery/gallery.css` |
| 隱藏標章底 | `--gl-flag-bg` | `#fbe9e7` | `src/stroke_order/web/static/gallery/gallery.css` |
| 隱藏標章字 | `--gl-flag-fg` | `#c62828` | `src/stroke_order/web/static/gallery/gallery.css` |
| 隱藏標章框 | `--gl-flag-border` | `#f2c1bc` | `src/stroke_order/web/static/gallery/gallery.css` |

**模式/區塊識別色**（5gf 成文——index.html 各模式欄位框的家族色，
值即既有視覺、不再行內散寫；`--warn-bg` 與 `--gl-warn-bg` 同值）：

| 角色 | Token | 色值 | 定義處 |
|---|---|---|---|
| 中性籤片底 | `--chip-bg` | `#fafaf8` | `src/stroke_order/web/static/index.html` |
| 中性籤片底（工具列） | `--chip-bg-alt` | `#f4f4f4` | `src/stroke_order/web/static/index.html` |
| 警示底 | `--warn-bg` | `#fff8e0` | `src/stroke_order/web/static/index.html` |
| 製造群框底/線 | `--callout-make-bg` | `#fafaf5` | `src/stroke_order/web/static/index.html` |
| 〃 | `--callout-make-accent` | `#cc8` | `src/stroke_order/web/static/index.html` |
| 青綠框底/線 | `--callout-teal-bg` | `#f5fafa` | `src/stroke_order/web/static/index.html` |
| 〃 | `--callout-teal-accent` | `#6aa` | `src/stroke_order/web/static/index.html` |
| 暖橘框底/線 | `--callout-warm-bg` | `#fff8f0` | `src/stroke_order/web/static/index.html` |
| 〃 | `--callout-warm-accent` | `#c96` | `src/stroke_order/web/static/index.html` |
| 綠框底/線 | `--callout-green-bg` | `#f0fff4` | `src/stroke_order/web/static/index.html` |
| 〃 | `--callout-green-accent` | `#494` | `src/stroke_order/web/static/index.html` |
| 藍紫框底/線 | `--callout-lavender-bg` | `#fafaff` | `src/stroke_order/web/static/index.html` |
| 〃 | `--callout-lavender-accent` | `#88c` | `src/stroke_order/web/static/index.html` |
| 曼陀羅裝飾框底/線 | `--callout-decor-bg` | `#fff8e8` | `src/stroke_order/web/static/index.html` |
| 〃 | `--callout-decor-accent` | `#c93` | `src/stroke_order/web/static/index.html` |
| 曼陀羅裝飾標題字 | `--decor-ink` | `#742` | `src/stroke_order/web/static/index.html` |

衍生：`--danger: var(--accent)`；`--info-accent: var(--primary)`（資訊
提示框左緣線——5gb 把原 `#46a`/`#4a90c2`/`#69a`/`#6998d9` 四種雜藍歸一
到主要動作藍）。內容渲染色（折線紅 `#c62828`/谷折藍
`#1565c0`/中線綠 `#149046`、禪繞/字帖描紅灰階）屬**輸出品語意**，
不受 UI 色盤約束。

## 3. 字體（Typography）

- UI 一律系統字疊：`-apple-system, "Noto Sans TC", "PingFang TC",
  "Microsoft JhengHei", sans-serif`（**不引外部 webfont**——免費層
  資源天花板＋離線可用）。
- 等寬（代碼/座標/G-code）：`ui-monospace, "SF Mono", Menlo, Consolas`。
- 書法字型（教育部楷/宋/隸、崇羲篆、思源黑）只出現在**內容渲染**
  （字帖預覽/SVG 輸出），永不用於 UI chrome。
- 層級：頁標題 22px；區塊標 14px、`uppercase`、`--muted`、字距 .5px
  ——刻意低調，讓內容區為主；正文 14px／行高 1.5；hint 13px `--muted`。

## 4. 元件（Component Styling）

**按鈕四階**（padding 7px 16px、radius 4px、hover `brightness(.96)`、
disabled `opacity:.5`、focus-visible `2px solid var(--focus)`）：

- `btn-primary`：藍實底白字、600 字重——每個表單**恰一顆**主要動作。
- `btn-secondary`：白底灰框——次要動作與下載。
- `btn-ghost`：透明無框 `--muted`——低調輔助。
- `btn-danger`：**白底紅字紅框**（不給紅實底——降低誤觸吸引力），
  且不可復原操作**必配二次確認**（E2E 要實測「攔得住」）。

慣例元件：卡片（白底 1px 邊、radius 8、shadow `0 1px 2px rgba(0,0,0,.04)`）；
空狀態句 `.preview-empty`——「（輸入◯◯後按「產生◯◯」以顯示）」句式
全站統一；產生成功前**下載鈕一律 disabled**；狀態列文字回饋
（「✓ 完成（點格子可逐字手寫）」）；隱藏標章（`--gl-flag-*` 三件組，
淺紅底深紅字）；資訊提示框（`--info-bg` 底＋`--info-accent` 左緣線
＋`--info-fg` 字）。

**動詞規範**：觸發產出的按鈕一律「產生◯◯」（不用「載入」「重繪」）；
下載鈕「↓ 下載 ◯◯」帶格式名。

## 5. 版面（Layout Principles）

- 間距刻度：`--space-1..6` ＝ 4/8/12/16/24px；表單列距 12px。
- 容器三檔（5ge 成文）：內容/設定頁 **960px 置中**（主頁）；瀏覽與
  工作區頁 **1400px**（分享庫/筆順練習）；全幕編輯器 **full-bleed**
  （卡片/經文編輯/立體字）——依頁面性質選檔，不硬套同一寬。
- 主頁：960px 置中、雙欄 grid（設定 vs 預覽），640px 以下折單欄。
- 導覽慣例：每個獨立頁面左上／右上帶「**← 回主頁**」（統一用 `←`，
  不用 `↩`）；工具頁另帶相鄰功能的深連結（如立體字→分享庫）。
- action-bar 三區：導覽｜主要動作（`margin-left:auto` 靠右跳出）｜
  下載（次要階）。
- **共用控制列鐵序**（5fu 定案）：字型風格 → 罕用字 → 資料源——
  全站同名、同序、相鄰；**不硬搬絕對位置**（尊重各表單語意分組）。
- 進階/少用參數收 `<details><summary>◯◯▾</summary>`；長表單的產生列
  可 `position:sticky` 貼底。

## 6. 深度與層級（Depth & Elevation）

只有三層，不玩 elevation 系統：紙面（`--bg`）→ 卡片（1px 邊＋極輕
shadow）→ `<dialog>`（原生遮罩）。分享庫卡片 shadow
`0 1px 3px rgba(0,0,0,.08)`、radius 4px。

## 7. 設計護欄（Guardrails — Do / Don't）

- ✅ 每個獨立 CSS 檔開頭帶 `[hidden]{display:none!important}` guard。
- ✅ 版本標籤一律注入（空殼＋JS 讀資產 `?v=`），**永不手刻版號**。
- ✅ 新分類/選項白名單只存單一事實源（service `ALLOWED_KINDS`／
  `hash.mjs`），route 與元件不重複持有清單。
- ✅ 訊息文字會換行——佈局測試用元素 id 錨定、幾何斷言留換行餘裕。
- ✅ HTML/CSS/JS 自包含單檔或本站模組；靜態資產 import 帶 `?v=`。
- ❌ 不引 CSS 框架、webfont、UI 元件庫（Bootstrap/Tailwind 等一律不用）。
- ❌ 不用紅色做肯定/送出動作（主工作頁；教師主題的朱紅主鈕見 §10）；
  不做無確認的不可復原操作。
- ❌ 不手寫十六進位色值散在元件裡——一律引用 token；新色先進本檔
  色表再使用。
- ❌ localStorage 以外不落任何本機儲存新機制（草稿既有慣例除外）。

## 8. 響應式（Responsive Behavior）

- 主斷點 640px：雙欄折單欄；工具列 `flex-wrap: wrap` 自然換行
  （主頁/卡片/立體字同此值）。例外成文：筆順練習雙欄工作區採 767px
  （檔內單一值，不分岔）；分享庫卡格 auto-fill 自適應、480px 收單欄。
- 觸控目標：按鈕最小 7px 垂直 padding；分享庫卡片整卡可點區明確。
- 行動版不得隱藏主要動作；下載群可換行但不收合。

## 9. AI 代理提示指引（Agent Prompt Guide）

開任何 UI 工作前：

1. 讀本檔＋`docs/PRINCIPLES.md` 相關節（§54/§57/§61/§62/§71~§74）。
2. 改色 → 查 §2 token 表；主要動作藍六處同值（index/card/sutra-editor/
   popup 的 `--primary`＋`--hw-accent`＋`--gl-accent`）要一起動；文件與
   CSS **同一批 commit**（`tests/test_design_md.py` 同步鎖會驗）。
   `--accent` 全站固定＝破壞性/錯誤紅——**任何頁面不得把 `--accent`
   定義成別的顏色**（5gd 前 card 曾定成藍、popup 曾定成綠，已根治）。
3. 新按鈕 → 先問「這是主要/次要/幽靈/破壞哪一階」；新預覽區 → 配
   空狀態句＋產生前 disable 下載。
4. 新頁面 checklist：`_versioned_page` 注入、`[hidden]` guard、
   系統字疊、640px 斷點、回主頁導覽。
5. 佈局變更 → 更新終局測試（§61），斷言用 id 錨定。
6. 先判斷頁面屬於哪套主題：教師面向頁（/teach、/guide、/myfont、/class）
   → §10 教師主題、載入 `teacher/theme.css`、只用 `--t-*`；其餘 → §2 藍色
   主題。**同一頁不混兩套**。
7. 教師頁要用元件 → 先查 §10.4 使用時機表；要加新主題 → 照 §11 清單。

## 10. 教師主題（Teacher Theme，v0.14.300 起）

第二套正式主題，**只套在教師面向頁**：`/teach`、`/guide`、`/myfont`、
`/class`。主工作頁維持 §2 藍色主題。來源：2026-11 借鏡「國字筆順與字詞
寶典」（Gemini Canvas 教師作品）的美工與版面——老師社群對「同樣內容、
成品感包裝」的反應是需求證據（§90）；色值與元件為本站自訂，非複製。

**視覺氣質：「溫暖的課本，清楚的示範。」** 給投影與課堂用：暖米紙面
＋淡點狀網格、白色大圓角卡片、大字、大按鈕配圖示；主角是**米字格裡的
那個字**。不加漸層、不加裝飾動畫（筆順動畫是內容，不是裝飾）。

### 10.1 色彩語意（與 §2 不同，不混用）

- **朱紅 `--t-primary`＝主要動作與筆順重點**（產生、播放；動畫中「目前
  這一筆」）。每個表單仍**恰一顆**主要動作。
- **墨綠 `--t-practice`＝練習與下載**（描紅練習、下載寫字格／字型）。
- **暖黃 `--t-hint-*`＝提示與例句**（資料來源徽章、例句左緣線、提示框）。
- **破壞性動作一律 `.t-btn-ghost`＋二次確認，永不填色**——避免與朱紅
  主鈕混淆。
- token 一律 `--t-` 前綴，與 §2 的 `--primary`/`--accent` 不同名
  （5gd 同名異義教訓）。

| 角色 | Token | 色值 | 定義處 |
|---|---|---|---|
| 暖米紙面 | `--t-bg` | `#f7f4ee` | `src/stroke_order/web/static/teacher/theme.css` |
| 紙面點狀網格 | `--t-dot` | `#e6dfd2` | `src/stroke_order/web/static/teacher/theme.css` |
| 卡片表面 | `--t-surface` | `#fff` | `src/stroke_order/web/static/teacher/theme.css` |
| 墨（主文字） | `--t-fg` | `#2b2622` | `src/stroke_order/web/static/teacher/theme.css` |
| 輔助文字 | `--t-muted` | `#6b6158` | `src/stroke_order/web/static/teacher/theme.css` |
| 卡片邊線 | `--t-line` | `#ebe5da` | `src/stroke_order/web/static/teacher/theme.css` |
| **朱紅（主要動作）** | `--t-primary` | `#c8382f` | `src/stroke_order/web/static/teacher/theme.css` |
| **墨綠（練習/下載）** | `--t-practice` | `#2f6b4f` | `src/stroke_order/web/static/teacher/theme.css` |
| 提示徽章底 | `--t-hint-bg` | `#fff6d8` | `src/stroke_order/web/static/teacher/theme.css` |
| 例句左緣線 | `--t-hint-line` | `#f2c94c` | `src/stroke_order/web/static/teacher/theme.css` |
| 提示字 | `--t-hint-fg` | `#7a4f00` | `src/stroke_order/web/static/teacher/theme.css` |
| 字片／次要鈕底 | `--t-soft` | `#f3efe8` | `src/stroke_order/web/static/teacher/theme.css` |
| 字義卡底 | `--t-sense-bg` | `#faf8f4` | `src/stroke_order/web/static/teacher/theme.css` |
| 米字格外框 | `--t-mizi` | `#e0a39e` | `src/stroke_order/web/static/teacher/theme.css` |
| 米字格虛線 | `--t-mizi-guide` | `#ebbcb7` | `src/stroke_order/web/static/teacher/theme.css` |
| 焦點圈 | `--t-focus` | `#e07a72` | `src/stroke_order/web/static/teacher/theme.css` |
| 結構要訣輔助線 | `--t-guide` | `#3d5a8c` | `src/stroke_order/web/static/teacher/theme.css` |

對比實測（WCAG AA ≥4.5:1）：白字/朱紅 5.17、白字/墨綠 6.29、輔助字/
米底 5.50、提示字/黃底 6.59、朱紅字/米底 4.71。

### 10.2 元件（class 皆 `.t-` 前綴，定義在 `teacher/theme.css`）

- **頁面**：`<body class="t-page">`；**頂列** `.t-header`＝`.t-logo`（朱紅
  方塊白字）＋`.t-title`（h1＋一句用途）＋`.t-badge`（資料來源，如
  「教育部資料」）＋`.t-right`（範例字片、回主頁）。
- **按鈕**：`.t-btn`（radius 10、600 字重、可配圖示字元）＋
  `-primary`（朱紅）／`-practice`（墨綠）／預設柔和底／`-ghost`；
  `.t-btn-lg` 用於頁面級主動作。切換型按鈕用 `aria-pressed`。
- **卡片** `.t-card`：白底、radius 16、`--t-shadow`；卡片標題 h2 可帶
  右側 `.t-sub` 說明。
- **字片** `.t-chip`（可點的字/詞；`.big` 用於單字切換、`.on` 目前、
  `.done` 已完成）。
- **米字格** `.t-mizi`：紅框＋十字與對角虛線，內容放 SVG/canvas。
- **字義卡** `.t-sense`：`.n` 編號＋釋義＋`.ex` 例句（暖黃左緣線）。
- **提示框** `.t-note`、狀態列 `.t-status`（`.ok` 墨綠／`.warn` 暖黃字）、
  頁尾 `.t-footer`（資料來源一行）。
- **筆順播放器** `teacher/player.mjs`（`StrokePlayer`：播放／逐筆／全部／
  速度／淡灰底字）＋容器 `.t-mizi.t-glyph`：已寫筆畫墨色、**目前這一筆
  朱紅**、底字 `--t-line`。/teach、/class 共用，不各寫一份。
- **字義卡資料** `teacher/dictcard.mjs`：教育部釋義依「1.」「2.」切義項、
  依第一個「[例]」分釋義與例句；**只切版面、文字逐字保留**（CC BY-ND，
  node 測試鎖逐字守恆）。

### 10.3 版面

- 頂列全寬；內容 `.t-main` 1080px 置中（說明頁 `.narrow` 760px）。
- 工具頁兩欄 `.t-cols`：**左＝示範（米字格＋播放控制＋分解圖）、右＝
  查字（字卡＋字義＋造詞）**；760px 以下折單欄（示範在上）。
- 頁面級主動作（產生／下載寫字格）放在頂部輸入列、大按鈕；其餘控制
  就近放在所屬卡片內。
- §1 的「無大圓角」「樸素」只約束主工作頁；教師主題以本節為準。其餘
  護欄（不引 webfont/框架、token 不散寫、`[hidden]` guard、版本注入、
  下載鈕產生前 disabled、動詞規範）**兩套主題共用**。

### 10.4 元件使用時機（給人也給 AI 看）

> 寫教師頁前先查這張表：**用得到的元件一律用表上的，不自刻**。
> 同步鎖：`theme.css` 裡每一個 `.t-` class 都必須出現在本表（
> `tests/test_design_md.py`），新增元件不補表就紅燈。

| 元件 | class | 用途 | 什麼時候用 | 不要用在 |
|---|---|---|---|---|
| 頁面 | `.t-page` | 暖米點陣紙面、字疊 | 每個教師頁的 `<body>` | 主工作頁（§2 藍色主題） |
| 頂列 | `.t-header` | 標誌＋標題＋徽章＋右側導覽 | 每頁一個，放最上方 | 卡片內的小標題 |
| 標誌 | `.t-logo` | 朱紅方塊、一個字 | 頂列最左，用頁面代表字（課、教、字、筆） | 當按鈕或連結 |
| 標題區 | `.t-title` | h1＋一句用途 | 頂列中段 | 長段說明（放卡片） |
| 頂列右側 | `.t-right` | 範例字片、說明、回主頁 | 頂列最右 | 主要動作（放輸入列） |
| 內容區 | `.t-main` | 1080px 置中；`.narrow` 760px | 每頁一個；說明頁加 `.narrow` | 巢狀 |
| 兩欄 | `.t-cols` | 左示範｜右查字，760px 下折單欄 | 工具頁（/teach、/class） | 說明頁、表單頁 |
| 卡片 | `.t-card` | 白底大圓角容器；h2＋`.t-sub` | 一個主題一張卡 | 卡中卡 |
| 卡片副標 | `.t-sub` | h2 右側小字說明 | 補一句狀態或提示（第 n／N 筆） | 主要資訊 |
| 按鈕 | `.t-btn` | 柔和底基本鈕；切換型加 `aria-pressed` | 次要動作（下一筆、全部） | 連結文字 |
| 主要鈕 | `.t-btn-primary` | 朱紅 | 這張卡／這個表單**唯一**的主要動作（產生、播放） | 刪除、清除；同區第二顆 |
| 練習鈕 | `.t-btn-practice` | 墨綠 | 練習與下載（下載寫字格、下載字型、描寫模式） | 一般送出 |
| 幽靈鈕 | `.t-btn-ghost` | 透明底灰字 | 低調切換、清除、移除（**破壞性一律用這個＋確認**） | 主要動作 |
| 大按鈕 | `.t-btn-lg` | 加大尺寸 | 頁面級動作（頂部輸入列） | 卡片內控制 |
| 字片列 | `.t-chips` | 字片的換行容器 | 包一組 `.t-chip` | 單一字片 |
| 字片 | `.t-chip` | 可點的字／詞；`.big` 單字切換、`.on` 目前、`.done` 已完成 | 範例字、逐字切換、造詞換查 | 一般按鈕動作 |
| 徽章 | `.t-badge` | 暖黃小標；`.meta` 中性灰；`.hint-radical` 灰底藍框（偏旁要訣） | 資料來源、注音／部首／筆畫等屬性、結構要訣文字 | 可點的東西 |
| 米字格 | `.t-mizi` | 紅框＋十字對角虛線，內放 svg／canvas | 單字示範、描寫格 | 多字排版（用 /api/grid） |
| 筆順播放容器 | `.t-glyph` | 配 `teacher/player.mjs`：底字 `.ghost`、筆畫 `.ink`、目前 `.cur`、關底字 `.no-ghost`；結構要訣 `.hints`（加 `.show-hints` 才顯示，`--t-guide` 藍墨虛線／圓圈） | 和 `.t-mizi` 同元素，放 `StrokePlayer`；要訣用 `setHints()`＋`showHints()` | 自寫動畫或自畫要訣線（一律用 player.mjs） |
| 字義卡 | `.t-sense` | `.n` 編號、`.ex` 例句、`.lab` 例字標 | 教育部釋義，經 `dictcard.mjs` 切卡 | 自己改寫的釋義文字（CC BY-ND 不改寫） |
| 提示框 | `.t-note` | 暖黃底左緣線 | 一句提醒、注意事項 | 錯誤訊息（用 `.t-status.warn`） |
| 狀態列 | `.t-status` | `.ok` 墨綠、`.warn` 暖黃字；空的時候可隱藏 | 載入中、成功、失敗的一行回饋 | 長段說明 |
| 頁尾 | `.t-footer` | 資料來源與授權一行 | 每頁一個，標出處 | 操作按鈕 |

## 11. 新增一套主題的做法（Theme Recipe）

> 借鏡 Meta Astryx（2026-06 開源）的作法：**主題＝一組 CSS 自訂屬性
> 覆寫**，元件不分叉。本站目前兩套（§2 藍色主工作頁、§10 教師主題），
> **沒有需求證據不加第三套**（Blueprint 原則 1）；本節是「真的要加時」
> 的照抄清單。

1. **先有證據**：說得出哪群使用者、哪幾頁、為什麼現有兩套不夠（例：
   投影機高對比）。寫 ADR，QODA 走完。
2. **選前綴**：token 用 `--<x>-*`、class 用 `.<x>-*`，`<x>` 一到兩個字母，
   不得與既有 `--t-`、`--hw-`、`--gl-`、`--primary`/`--accent` 撞名
   （5gd 同名異義教訓）。
3. **一個檔案**：`static/<名稱>/theme.css`；開頭 `[hidden]` guard，色值
   **只准出現在 `:root`**，規則一律引用 token。
4. **語意先寫**：在本檔新增一節，說清楚每個顏色代表什麼動作（主要／
   練習／提示／破壞性怎麼處理），與既有主題不同處要明講。
5. **顏色表**：照 §2／§10.1 的機器可讀四欄表格（角色｜token｜色值｜
   定義檔路徑，後三欄用反引號）逐列寫，同步鎖自動驗。
6. **對比**：文字對底色全部 ≥ 4.5:1（WCAG AA），實算後寫進該節。
7. **元件表**：照 §10.4 的五欄格式列每個 class 的使用時機。
8. **守門測試**：在 `tests/test_design_md.py` 的 `THEMES` 登記一筆（css
   路徑、前綴、body class、套用頁面、專屬色）——就自動套上：頁面必載入
   主題檔、不自訂 §2 token、`<head>` 不散寫色值、專屬色不外流、主工作頁
   不載入、元件表同步、無填色破壞鈕。
9. **頁面**：只在該主題頁載入；**同一頁不混兩套**；§9 第 6 點補上頁面清單。

