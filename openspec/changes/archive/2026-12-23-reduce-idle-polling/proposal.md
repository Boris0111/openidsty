# Proposal

## Why

正式服務的背景作業大多沒有產出。依 2026-12-14 的正式備份：

- 110,844 筆 Prefect flow run 中，108,523 筆（97.9%）是每分鐘一次的補派檢查。`prefect.dump` 為 61.9 MB，占每份備份的 79%。
- 2026-11-01 起的 13,945 次來源作業中，SEC 申報占 6,911 次，只取得 37 筆新資料。
- `ir-nvidia`、`ir-tsmc`、`tsmc-node-metrics` 共執行 1,233 次，從未成功，最後錯誤都是 HTTP 403。2026-12-23 查詢正式資料庫，三者仍沒有成功紀錄。

## What Changes

- 研究發布與來源更新的補派檢查，由每 60 秒改為每 15 分鐘。
- SEC 申報（`sec-submissions`）由每小時改為每日更新，與 SEC 營收相同。
- 上述三個從未成功的來源改為人工維護，停止自動請求。來源條目、解析程式與離線樣本保留，網站開放擷取後可改回自動。
- 指標的來源為人工維護時，缺口說明標示「人工維護，不自動擷取」，讀者仍看得到沒有數值的原因。

不在範圍內：移除 Prefect、合併 worker 佇列、清除既有 flow run 歷史，以及曾經成功但目前回 403 的來源（`aaon-earnings-metrics`、`moea-industrial-production`、`ocp-cold-plate`）。

## Capabilities

### New Capabilities

### Modified Capabilities

- `official-information-ingestion` — SEC 申報改為每日；補派檢查有明定間隔；從未成功的來源可改為人工維護。
- `theme-indicators` — 指標來源為人工維護時，標示不自動擷取。

## Impact

- `backend/app/deploy.py`、`source_updates.py`、`indicator_api.py`、`industry-map/sources.yaml` 及其測試與文件。沒有資料庫遷移，也沒有 API 形狀變更。
- `sources.yaml` 屬於研究版本內容，合併後 `main` 的內容 hash 會與目前發布的版本不同。排程讀取的是 image 內的檔案，部署後即生效，不需要另外發布研究版本。
