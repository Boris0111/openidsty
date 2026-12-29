# Proposal

## Why

公開網站（industryflow.pages.dev）只有研究結構，沒有事件；事件只能在本機正式服務閱讀。讀者因此看不到「最近發生什麼、落在哪個環節」，而這正是產業地圖要回答的問題。維護者於 2026-12-25 決定公開網站也要有事件，並每日自動更新。

科技新報與 Semiconductor Engineering 的條款都要求轉載前先取得同意，所以公開內容只到標題與連結，不含任何摘錄。

## What Changes

- 公開網站恢復「事件」導覽，分「官方與報導」與「傳聞觀察」兩個分頁，兩頁使用同一種列表。每則列出標題、來源、日期、資訊性質，以及本站分類的環節、題材與公司。標題開啟原文，分類連回站內研究。
- 傳聞逐則標示「未證實」。頁面顯示事件更新時間；超過 48 小時未更新、讀取失敗或暫停提供時，明確說明。
- 新增獨立的公開事件檔，不混入研究快照。欄位採白名單，不含內文、摘錄與執行狀態。收錄最近 60 天、直接對應到環節或題材的非例行事件。
- 來源逐一核准才公開，維護者可隨時停用單一或全部來源。第一版核准科技新報四個分類與 Semiconductor Engineering。
- 新增每日自動更新：匯出、檢查、只替換事件檔、部署、核對、記錄。底稿固定為上次經維護者同意公開的網站輸出，不會順帶公布新研究或新程式。任一步失敗就停止，網站保留舊內容。
- 新增由維護者執行的整站部署指令，部署成功後登記為每日更新的底稿，取代目前手動輸入的 wrangler 指令。
- `AGENTS.md` 只為每日事件更新增加自動部署的例外；研究與程式的公開更新仍逐次徵得同意。

不在範圍：

- 摘錄、內文、AI 摘要與事件詳情頁。
- 題材頁與環節頁內的事件清單、影響路徑、指標數值。
- 證交所與櫃買中心公告：授權條款未確認，且目前保存的網址是 API 端點，不是可閱讀的原文頁。SEC 申報只對應公司、不對應環節或題材，也不收錄。
- 本機服務事件頁的改版，以及公司入口合併、麵包屑等先前的檢視發現。

## Capabilities

### New Capabilities

- `public-event-feed`：公開網站的事件清單，涵蓋公開欄位、收錄範圍、來源核准與停用、閱讀方式，以及每日自動更新的界線與失敗處理。

### Modified Capabilities

- `public-research-snapshot`：研究快照仍不含事件，但公開網站可另有事件清單；部署規則增加每日事件更新的例外。
- `platform-runtime`：對網際網路公開的內容，由「只有研究靜態快照」改為「研究靜態快照與公開事件檔」。

## Impact

- **後端**：新增 `backend/app/public_events.py`（匯出與欄位檢查），唯讀查詢既有事件與分類，不改資料庫結構與 API。
- **前端**：`Shell.tsx` 導覽、公開版專用事件頁、`build-static.mjs`、`serve-static.mjs`、靜態頁測試與 fixture。本機服務的頁面不變。
- **維運**：`scripts/research_lab.py` 新增兩個動作，邏輯放在新的 `scripts/public_site.py`；`scripts/research_drill.py` 新增不會部署的演練動作；新增一個 Windows 工作排程。
- **依賴**：在 `tools/wrangler/` 鎖定 wrangler 版本，只安裝在部署目錄。
- **祕密**：部署目錄新增 `.env.public-site`，內容由維護者自行建立。
- **設定與文件**：`data/public-event-sources.yaml`、`docs/public-snapshot.md`、`docs/research-deployment.md`、`docs/research-navigation.md`、`README.md`、`AGENTS.md`。
- **外部**：公開網站的內容與更新頻率改變；Cloudflare Pages 每天多一次部署。
