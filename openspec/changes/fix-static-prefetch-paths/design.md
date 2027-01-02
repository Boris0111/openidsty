# Design

## Context

`next build`（`output: 'export'`）為每頁的每個路由區段各輸出一個 `.txt`，供瀏覽器端的 router 預先讀取。檔名由 `convertSegmentPathToStaticExportFilename` 產生：`/events/__PAGE__` → `__next.events.__PAGE__.txt`。

`dist/export/index.js` 以 `path.relative()` 列出區段檔，Windows 得到 `events\__PAGE__`。上述函式只替換 `/`，留下的 `\` 在寫檔時成為資料夾。瀏覽器端以 `/` 組路徑，所以要求的名稱始終是點號版本。

`build-static.mjs` 把 `.static-build/out` 複製到 `out`，之後加入快照、檢查排除的路由、掃描外洩內容，再跑靜態 E2E。

## Goals / Non-Goals

**Goals**

- Windows 與 Linux 建置出相同的檔名。
- 上游修正後不需要回頭移除，也不會出錯。

**Non-Goals**

- 修正 Next.js 本身。
- 改變預先讀取的行為或範圍。

## Decisions

**1. 建置後移動檔案，不修改 `node_modules`。**
檔名規則固定（資料夾層級換成點號），移動即可還原。修改套件需要 patch 工具或新套件，每次升級都要重做。
改由 Linux 容器建置也能避開，但維護者的建置環境會變得更重，未採用。

**2. 移動而不是複製。**
沒有任何程式會要求子資料夾版本，留著只會多出沒有用途的公開檔案。

**3. 只處理名稱以 `__next.` 開頭的資料夾，且只接受其中的 `.txt`。**
`__next.` 是 Next.js 保留的前綴，不會碰到快照與一般頁面。遇到其他副檔名，或目標檔名已存在，就讓建置失敗，因為那代表上游的輸出格式改變，需要人工確認。

**4. 在複製到 `out` 之後、外洩掃描之前執行。**
掃描因此讀到最終會公開的檔名與內容。`snapshot-parity` 比對快照資料，不讀這些檔案，不受影響。

**5. 404 檢查另立一份 E2E，不改 `visit()`。**
`visit()` 只檢查 `/snapshot/` 與 `/feed/`。新測試監看同一網站的所有回應，並以連結換頁，才會觸發預先讀取。這份測試不限合成快照，真實快照的建置也會執行。
`redesign-reader-theme` 正在修改 `tests/static/snapshot.ts`，獨立檔案也避免衝突。

## Risks / Trade-offs

- [CI 在 Linux，新的 E2E 在 CI 上無法重現原本的錯誤] → 單元測試以暫存資料夾重建 Windows 的輸出結構，在兩個平台都能驗證移動規則。E2E 則在維護者主機的每次公開建置執行。
- [Next.js 日後改變檔名規則] → 新的 E2E 會出現 404 並擋下建置。

## Migration Plan

沒有資料遷移。merge 後，下一次維護者同意的公開建置即生效。回退方式是還原 commit 後重新建置。
