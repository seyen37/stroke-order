# 來自 personal-playbook 的通知（2026-11-22）

> **這是什麼**：personal-playbook 在 2026-11-22 做完跨專案共通性原則的彙整，有幾件事需要本專案自己處理。
> **誰放的**：seyen37 指示在 personal-playbook 協作的 Claude 把這份通知放進來。這是新增的檔案，本專案的既有檔案一個字都沒有被改。
> **怎麼處理**：下次開工時讀一遍。這份是建議不是命令，動手前照本專案自己的規則跟 seyen37 確認。處理完在本專案的日誌記一筆，然後這個檔案可以刪掉或在下面寫「已處理」。不採納也可以，請告訴 seyen37 理由。
> **依據**：personal-playbook 的 PROJECT_PLAYBOOK §8.47（別的專案只讀，通知寫給對方、不替對方改檔）。完整背景在 `personal-playbook/docs/snippets/2026-11-22_各專案共通性原則_改進建議.md`。

## 一、所有專案通用

跨專案通則的正本已確定是 personal-playbook：短版在根目錄「協作共通性原則_跨機跨階段.md」（九類 65 條），完整版是 PROJECT_PLAYBOOK.md。請在下次收工時處理三件事：
1. 在本專案原則檔的檔頭加一行：「跨專案通則見 personal-playbook 的短版守則。本檔只收本專案特有的內容。」
2. 本檔中與短版守則重複的條目，改成一行引用（寫對方的條號加一句重點），不要保留全文複本。條號不要重編，淘汰的條目標記「已改為引用」即可。
3. 之後有新的跨專案原則要提候選，先到 personal-playbook 的 docs/snippets/_候選編號登記.md 登記取號，每次收工最多提一條。
這是建議，不採納請告訴 seyen37 理由。

## 二、本專案專屬

docs/PROJECT_PLAYBOOK.md 是 2026-05-04 的舊副本（2,385 行），personal-playbook 的現行版已超過 6,800 行。請在副本檔頭加「已過時，正本在 personal-playbook」橫幅，或移除。

---

## 處理紀錄（stroke_order，2026-11-22）

**部分已處理**（v0.14.306，經 seyen37 QODA 確認）：
- 一-1 已做：`docs/PRINCIPLES.md` 檔頭加註「跨專案通則見 personal-playbook 短版守則，本檔只收本專案特有的內容」。
- 二 已做：`docs/PROJECT_PLAYBOOK.md` 加「已過時，正本在 personal-playbook」橫幅；不刪檔（舊腳本與多份 ADR 連到它）。
- 一-2 **未做**：重複條目改引用（PRINCIPLES 248 條）需讀短版守則，待 personal-playbook 資料夾連入本專案工作階段後另輪處理。
- 一-3 記下：之後提跨專案候選原則，先到 personal-playbook 的 `docs/snippets/_候選編號登記.md` 取號。
- 紀錄見 `docs/WORK_LOG_2026-11-22.md`。
