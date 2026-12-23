# Tasks

## 1. 排程與更新頻率

- [x] 1.1 `app/deploy.py` 的兩個補派排程改為 15 分鐘，由單一常數設定。以測試驗證五個 deployment 的名稱、間隔與並行上限，並以暫時的 Prefect server 驗證：先登錄舊排程再登錄新排程後，只剩一個啟用中的 900 秒排程，舊的預排 run 已清除。（2026-12-23：在正式版 image 的離線暫時 Prefect 3.8.8 server 驗證，60 秒排程換成單一 900 秒排程，122 筆舊的預排 run 清為 0；重複登錄與改回舊版結果都正確。）
- [x] 1.2 `source_updates.interval()` 將 `sec-submissions` 改為 24 小時。以測試驗證 SEC 申報與營收皆為每日，公告仍為每小時。

## 2. 人工維護的來源

- [x] 2.1 `ir-nvidia`、`ir-tsmc`、`tsmc-node-metrics` 改為 `manual`，註記日期、原因與原 adapter。執行 `python scripts/validate_map.py`，並以測試驗證三者不會排入作業。
- [x] 2.2 指標來源為人工維護時，在缺口標示不自動擷取，且不顯示先前的錯誤。以測試驗證。

## 3. 文件與驗證

- [x] 3.1 更新 `docs/research-source-updates.md`、`docs/research-publication.md`、`docs/sources.md` 與 `docs/metric-source-operations.md` 中的間隔、頻率與操作說明。
- [x] 3.2 執行地圖驗證、驗證器測試與後端離線測試，全部通過。（2026-12-23：地圖驗證、66 類失敗案例與 271 項維運測試通過；後端 284 passed、103 skipped。`test_managed_git_does_not_touch_development_index_or_allow_schema_edits` 在 Windows 預設暫存路徑會因路徑過長失敗，未修改的 `main` 也一樣，改用較短的 `--basetemp` 後通過。）
- [x] 3.3 在演練環境對 PR 提交執行 `deploy-rehearsal`、`rollback-rehearsal` 與 `pg-check --suite all`，記錄提交、smoke 與測試結果。（2026-12-23，提交 `d3235e0`：沿用演練環境既有的資料，先部署正式版基準 `a97894b`，再預演部署，smoke 六項全過，52 張表只有 `public.sources` 變動，遷移維持 `0018`。預演回退到 `a97894b`，六項全過，52 張表不變。`pg-check --suite all` 164 passed、3 skipped，528.5 秒。演練資料還原自 `20261208T193009Z`，不是最新備份；演練環境不啟動 Prefect，排程替換由 1.1 的暫時 server 驗證。）
