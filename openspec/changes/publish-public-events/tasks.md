# Tasks

## 1. 來源核准與事件匯出

- [x] 1.1 新增 `data/public-event-sources.yaml`，核准科技新報四個分類與 Semiconductor Engineering，記錄條款網址、查核日期與依據；`pending` 記錄證交所、櫃買中心、SEC 與 TPCA 的原因。以測試確認每個 ID 都在 `industry-map/sources.yaml`，且缺欄或重複 ID 時失敗。
- [x] 1.2 查核證交所與櫃買中心開放資料的授權條款，以及是否有可閱讀的逐則公告網址，把來源連結與結論寫入 `pending`。兩者未確認前維持不公開。
- [x] 1.3 在 `backend/app/public_events.py` 實作允許清單檢查。以測試驗證多鍵、少鍵、錯誤列舉值、非 https 網址、傳聞混入報導與超長標題都會被拒絕或依 design 處理。
- [x] 1.4 實作匯出查詢與 CLI。以後端測試驗證：內文與分類片段的文字不在輸出；例行、日期不明、超過 60 天、未來日期、只有 `background` 或只有公司的事件不收錄；公開版本沒有的分類不輸出；未核准來源列出則數；`as_of` 取自來源的成功擷取時間；查詢數不隨事件數增加。
- [x] 1.5 在 `docs/public-snapshot.md` 說明事件檔的欄位、收錄範圍、來源核准方式，並更新「公開什麼、不公開什麼」表。以測試或人工比對確認欄位表與允許清單一致。

## 2. 公開版事件頁

- [x] 2.1 建立合成事件檔 fixture，涵蓋報導、傳聞、內容提及、多種日期精確度與超過 30 則的清單，並由 Python 測試以 1.3 的檢查函式核對。
- [x] 2.2 更新 `build-static.mjs`：疊上 `public-app/`、`_headers` 加入 `/feed/*`、確認事件頁存在且沒有事件詳情頁，其餘私人路由仍排除。更新 `serve-static.mjs` 的 `--feed`。以合成快照完成一次靜態建置，確認 `out/` 不含 `feed/`。
- [x] 2.3 建立 `PublicEvents.tsx` 與事件頁，恢復公開版「事件」導覽，並處理 `/next?view=observations`。以靜態 E2E 驗證兩個分頁的列表、篩選與載入更多行為相同，標題開原文，分類開站內頁，返回後保留分頁與篩選，傳聞逐則標示未證實。
- [x] 2.4 完成讀取失敗與重試、暫停提供、篩選無結果、超過 48 小時與版本不一致五種狀態，以靜態 E2E 逐一驗證文案不同，且讀取失敗不顯示為沒有事件。
- [x] 2.5 更新 `behavior.spec.ts` 與 `crawl.spec.ts`：題材頁仍沒有事件清單、`/events/<id>` 與其他私人路由仍為 404、全程沒有 `/api` 請求、390px 沒有水平溢出、鍵盤可操作分頁與篩選。執行前端型別、unit 與本機服務的離線 E2E，確認本機事件頁不變。
- [x] 2.6 更新 `docs/research-navigation.md` 的公開版導覽說明，內容與 2.3 的實際行為一致。

## 3. 部署與每日更新

- [x] 3.1 在 `tools/wrangler/` 鎖定 wrangler 版本。以 `npm ci` 與 `--version` 驗證安裝，並以該版本的 `--help` 核對 design 使用的旗標；`git status` 沒有未追蹤檔案。
- [x] 3.2 在 `scripts/public_site.py` 實作事件檔組成、停用清單、底稿 digest 與暫存資料夾。以單元測試驗證：只有 `feed/events.json` 與底稿不同；底稿缺檔、內容改變或含 `feed/` 時拒絕；停用單一來源、全部來源與沒有 `export.json` 時輸出正確。
- [x] 3.3 實作 wrangler 呼叫、公開網址核對、紀錄與撤下舊部署。以替身測試驗證：匯出、檢查、部署、核對各步失敗時不進行後續步驟，也不改變登記的底稿；整組為空時失敗；只撤下紀錄中的部署；撤下失敗會在下次重試；含憑證的錯誤訊息在紀錄與畫面中已遮蔽。
- [x] 3.4 在 `research_lab.py` 加入 `public-site-deploy` 與 `public-events-update`，含 lock、防護、當日已成功時略過，並在 `status` 顯示公開網站區塊。以測試驗證每日更新沒有指定底稿的參數、回退期間拒絕一般更新但允許停用、非部署目錄拒絕。
- [x] 3.5 更新 `docs/public-snapshot.md` 的部署、憑證設定、每日排程的建立與移除、停用來源及回復步驟，並移除手動 wrangler 的日常做法。更新 `docs/research-deployment.md` 的動作清單與 `README.md`。逐一核對文件中的指令與 `--help` 相符。
- [x] 3.6 更新 `AGENTS.md`：對外公開內容的描述加入事件檔；自動部署的例外只限維護者啟用的 `public-events-update`，研究與程式的公開更新仍逐次徵得同意。由維護者在 5.4 一併確認文字。

## 4. 演練動作

- [x] 4.1 在 `research_drill.py` 加入 `public-events --site <folder>`，輸出可在本機瀏覽的暫存網站。以測試驗證它不讀 `.env.public-site`、不呼叫 wrangler，也不寫入部署目錄。
- [ ] 4.2 在 `docs/research-deployment.md`「合併前演練」加入這個動作，並依文件指令執行一次。

## 5. 合併前整合驗收

- [x] 5.1 執行地圖驗證、validator、根目錄與後端測試、前端型別、unit、離線 E2E、靜態建置與靜態 E2E，將指令與結果記入本 change 的 `acceptance.md`。
- [ ] 5.2 從本 worktree 以 `research_drill.py` 還原最新備份並部署本 branch，匯出快照、建置，再產生事件檔。記錄 commit、release ID、兩組則數、被略過來源、檔案大小與匯出時間，並抽查 10 則的標題、日期、原文網址及分類與資料庫一致。
- [ ] 5.3 在演練環境驗證停用單一來源、停用全部來源、底稿被改動，以及容器停止時仍可停用。將輸出記入 `acceptance.md`。
- [ ] 5.4 以 5.2 的網站在 1440px 與 390px 走查「事件 → 環節 → 返回」「傳聞觀察 → 題材 → 返回」與各異常狀態，保存截圖，交維護者做閱讀驗收，並確認 3.6 的文字。
- [ ] 5.5 處理閱讀驗收回饋，在最終版本重跑受影響的檢查，更新 `acceptance.md`。

## Workflow follow-up

- 全部任務完成後在本 branch 執行 archive、同步主 specs，再 push 並開 PR。
- 合併後徵得維護者同意，再部署正式服務。
- 維護者自行建立 Cloudflare token 並寫入部署目錄的 `.env.public-site`；token 不貼進對話。
- 首次 `public-site-deploy` 前另行徵得同意。完成後抽查公開網址，並列出先前手動建立的部署，由維護者決定撤下。
- 手動執行一次 `public-events-update`，記錄耗時與結果，再徵得同意建立 Windows 工作排程。
- 排程第一次自動成功後核對公開網站與紀錄，結果依 `AGENTS.md` 另建 worktree 記入 `docs/research-acceptance.md`。
