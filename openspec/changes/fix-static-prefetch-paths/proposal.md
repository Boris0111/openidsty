# Proposal

## Why

公開版換頁前會先下載下一頁的資料，讓點選後立即顯示。在 Windows 建置的輸出中，這些檔案有一部分的檔名不對，瀏覽器要求時得到 404：

| 瀏覽器要求 | 實際輸出 |
|---|---|
| `/events/__next.events.__PAGE__.txt` | `/events/__next.events/__PAGE__.txt` |
| `/themes/hbm4/__next.themes.$d$id.__PAGE__.txt` | `/themes/hbm4/__next.themes/$d$id/__PAGE__.txt` |

原因在 Next.js：匯出時以 `/` 換成 `.` 產生檔名，但 Windows 的路徑分隔符是 `\`，所以沒有被替換，變成子資料夾。上游 issue [#85374](https://github.com/vercel/next.js/issues/85374) 與修正 PR [#99058](https://github.com/vercel/next.js/pull/99058) 在 2027-01-02 都還未關閉，16.5.3 與 canary 的這段程式碼相同，所以升級 Next.js 不會解決。

影響：頁面仍可閱讀，瀏覽器會改抓完整頁面。但預先讀取失效，每次換頁多出失敗的請求，也讓真正缺檔的 404 難以分辨。公開網站由維護者的 Windows 主機建置；CI 在 Linux 建置，所以一直沒有發現。

## What Changes

- 靜態建置在 Next.js 匯出之後，把放進子資料夾的預先讀取檔移到瀏覽器要求的檔名，動態路徑一併處理。檔名本來就正確時（Linux，或上游修正後）不做任何事。
- 新增靜態 E2E：走過首頁、供應鏈、公司、題材、題材詳情與事件，對同一網站的請求不得有 404。

不在範圍內：

- 升級 Next.js 或修改 `node_modules`。
- 部署公開網站。修正在下一次以 `public-site-deploy` 公開新建置時生效；每日 `public-events-update` 沿用已保存的輸出，不會帶入這項修正。

## Capabilities

### New Capabilities

無。

### Modified Capabilities

- `public-research-snapshot`：新增「換頁資料齊備，且與建置平台無關」的要求。

## Impact

- `frontend/scripts/`：`build-static.mjs` 與一個新模組。
- `frontend/tests/`：一份單元測試、一份靜態 E2E；`frontend/package.json` 的 `test:unit` 清單多一個檔案。
- `docs/public-snapshot.md`：建置步驟補一句。
- 不影響私人服務、API、資料庫、快照內容與公開網址。
