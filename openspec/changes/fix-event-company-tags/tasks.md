# Tasks

## 1. 比對規則

- [x] 1.1 新增 `data/company-mention-rules.yaml` 與讀取、驗證。以測試驗證每筆有理由、引用的公司存在，未知公司或欄位會失敗。
- [x] 1.2 新增 `backend/app/company_mentions.py`，依 design 的規則一次掃描。測試涵蓋 `on`／`On`／`SK On`、安森美與 onsemi、AMD／AMDOCS、新思科技、美超微、群聯電子、算力成本與力成擴產、三星與三星 SDI，以及只有 `ON`、`MU` 代號的情況與 `SK ON`、`ON/OFF`、`MU-MIMO`。
- [x] 1.3 以真實研究檔的全部公司名稱做一次檢查：每家公司至少有一個可命中的名稱，且沒有名稱同時指向兩家公司。

## 2. 套用到事件

- [x] 2.1 `link_events()` 改以已發布版本的公司名稱比對，並同步 `Event.mentioned`。以 PostgreSQL 測試驗證沒有舊代號的公司也會標示、事件主體維持 `direct`，且不重複標為提及。
- [x] 2.2 `mentioned_companies()` 改用同一模組，既有離線測試通過。
- [x] 2.3 以 PostgreSQL 測試驗證 `source_links` 會移除既有錯標、補上漏標，不改變環節、題材與日期，重跑結果相同。
- [x] 2.4 `source_links` 新增唯讀的比較輸出：列出每家公司前後的事件數與樣本標題，不寫入資料庫。

## 3. 文件與離線驗證

- [x] 3.1 更新 `docs/company-research.md`、`docs/industry-research.md` 與 `docs/research-dynamic-api.md`：名稱來源、例外清單的維護方式，以及何時需要重跑 `source_links`。
- [x] 3.2 執行地圖驗證、驗證器測試與後端離線測試，全部通過。（2026-12-31：地圖驗證、驗證器測試與 356 項維運測試通過；後端離線 387 passed、120 skipped。另在雲端以一次性的 PostgreSQL 16 執行 `pg-check --suite all` 的同一組測試檔，186 passed；這不取代 4.1 的演練。以公開事件檔 518 則的標題試跑：安森美剩 4 則、力成 0 則，38 則補上公司。）

## 4. 演練與閱讀驗收（需在維護者的電腦執行）

- [ ] 4.1 用最新正式備份還原演練環境，執行 2.4 的比較，再執行 `deploy-rehearsal`、`rollback-rehearsal` 與 `pg-check --suite all`。記錄 `source_links` 處理的事件數與耗時。
- [ ] 4.2 核對比較結果：標題與安森美、力成無關的事件不再標示它們，除非內文確實提到；聯發科與三星的漏標補上。增減最多的 10 家各抽查 5 則，並檢查全部只靠 `ON`、`MU` 代號命中的事件；發現誤判就補例外清單並重跑。
- [ ] 4.3 維護者閱讀本機演練環境的事件頁與比較結果，確認可接受。
