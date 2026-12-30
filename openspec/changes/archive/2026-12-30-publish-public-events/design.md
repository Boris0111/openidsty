# Design

## Context

動機見 `proposal.md` 的 Why，要求見三份 spec delta。以下是影響做法的現況：

- 公開網站是 Cloudflare Pages 專案 `industryflow` 的靜態輸出。`build-static.mjs` 排除 `app/events`，輸出保存為 `public-snapshot/<release_id>-site`，再手動用 wrangler 部署。每次部署都是整站切換，沒有「只上傳一個檔案」的做法。
- 事件與分類在 `public.events` 與 `research.event_entity_links`，後者以 `entity_id` 對應研究版本，並帶有 `relevance` 與 `source_nature`。傳聞判定以整則事件為單位。
- `leak_findings()` 是「禁止清單」，擋不住新增欄位，所以事件檔需要「允許清單」。
- 正式服務的動作都經過 `research_lab.py` 的 `production()`：部署目錄標記、`deployments/.lock` 與防護。每日備份已是 Windows 工作排程。
- Docker Desktop 由維護者手動啟動，早上固定時間的排程可能遇到服務未運行。

2026-12-25 對正式 API 的唯讀查詢（近 60 天、日期已知、非例行、環節或題材 `direct`、科技新報四個分類與 Semiconductor Engineering）：報導 535 則、傳聞 23 則，共約 9 則／天。網址沒有重複，沒有一則同時屬於兩組，全部是 https。

## Goals / Non-Goals

**Goals:**

- 每日更新在結構上不可能改變研究內容或程式，不靠操作者記得。
- 停用來源不依賴 Docker 或資料庫，隨時可以執行。
- 部署邏輯可在沒有 Cloudflare 憑證的環境測試與演練。

**Non-Goals:**

- 不提供公開 API、即時更新、RSS 或伺服器端篩選。
- 不改事件的擷取、分類規則與傳聞判定。
- 不處理多主機或雲端排程；主機沒開就不更新。

## Decisions

### D1. 事件檔獨立於快照，路徑固定

輸出 `/feed/events.json`，`_headers` 新增 `/feed/*` 規則：`Cache-Control: public, max-age=300`。`/*` 沒有設定 `Cache-Control`，所以不會與它合併成互相衝突的值。

```json
{"schema_version": 1, "release_id": "…", "as_of": "…", "window_days": 60, "paused": false,
 "reported": [{"title": "…", "url": "https://…", "source_name": "…", "source_nature": "report",
   "published_at": "…", "published_precision": "…", "date_semantics": "…",
   "links": [{"id": "segment-…", "kind": "segment", "name": "…", "relevance": "direct"}]}],
 "observations": []}
```

- `as_of` 取核准來源 `last_success` 的最大值。
- `published_at` 沒有值時用 `reported_at`，並由 `date_semantics` 說明日期意義。
- 標題超過 200 字時截斷。目前最長 104 字，這是防止來源異常的上限。

替代方案：放進 `/snapshot/<release_id>/`。該路徑是一年 `immutable` 快取，且會讓同一版本的快照每天不同，破壞「快照對應單一版本」。

### D2. 匯出與組成分成兩段

1. **匯出（容器內）**：新模組 `backend/app/public_events.py`，由部署中的 API image 以一次性容器執行，只掛載輸出目錄，做法同 `public-snapshot`。參數是公開網站的 `release_id`；核准來源由容器讀 image 內的 `data/public-event-sources.yaml`，因為部署目錄的 Python 只有標準函式庫，不能解析 YAML。輸出依來源分組的本機檔 `public-snapshot/events/export.json`，欄位已是公開允許的欄位，另附各來源的 `last_success` 與被略過來源的則數。
2. **組成（host 端純函式）**：`scripts/public_site.py` 讀 `export.json`，扣除停用來源，產生 `events.json`，再逐層核對允許清單。

SQL 只選取需要的欄位，不讀 `body`。收錄條件：`lifecycle='published'`、`routine=false`、日期在 60 天內且不晚於現在、至少一個環節或題材 `direct`、來源在核准清單。連結以公開網站的 `release_id` join `research.entity_snapshots`，輸出 `direct` 與 `mention`；`background` 是統計背景，不輸出。任一連結為 `rumor` 的事件只進 `observations`。

分兩段的理由：停用來源時只需重做第 2 段，Docker 沒開也能撤下。替代方案是直接打本機 `/api/v2/events` 再過濾，但回應含 `excerpt`，要靠事後刪除，且分頁多、無法固定公開版的 release。

### D3. 允許清單是唯一的格式定義

`backend/app/public_events.py` 定義每一層的允許鍵、型別與列舉值；多一個鍵、少一個鍵、網址不是 `https`、傳聞出現在 `reported` 都是失敗。檢查函式不依賴資料庫，host 端直接匯入使用，同 `leak_findings` 的做法。前端測試用的合成事件檔放在 `frontend/tests/static/`，由 Python 測試以同一函式核對，避免前後端各寫一份規則。

部署前另對暫存資料夾執行 `leak_findings()`，祕密值清單加入 Cloudflare token 與帳號 ID。

### D4. 來源核准進 Git，停用留在本機

- `data/public-event-sources.yaml`：`id`、`terms_url`、`checked_at`、`basis`，以及 `pending` 清單，記錄未核准來源與原因。測試確認每個 ID 都存在於 `industry-map/sources.yaml`。
- `deployments/public-events.json`：停用清單，只能減少公開來源，不能增加。

核准要經過 PR，停用要立即生效，所以分開。替代方案是在 `industry-map/sources.yaml` 加欄位，但該檔屬研究內容，改動會牽動研究發布。

### D5. 底稿與每日更新

`public_site.py` 維護三個檔案，都在部署目錄且被 Git 忽略：

- `deployments/public-site.json`：目前底稿的路徑、`release_id`、內容 digest（相對路徑與 SHA-256 的排序清單再雜湊）、commit、登記時間，以及逐檔的 SHA-256 清單，底稿被改動時才能列出是哪些檔案。
- `deployments/public-events.json`：停用清單（D4）。
- `deployments/public-events-log.jsonl`：每次執行的時間、動作、結果、則數、`as_of`、部署 ID、撤下結果與失敗原因。部署 ID 在 wrangler 回傳後立即先記一筆 `deployed`，核對或撤下途中失敗時，下次執行仍能撤下這份部署。

`research_lab.py` 新增兩個動作：

| 動作 | 用途 | 底稿 |
|---|---|---|
| `public-site-deploy --site <folder>` | 維護者明確執行。部署整站與當下事件，核對成功後登記底稿 | 由參數指定 |
| `public-events-update` | 每日排程。`--disable <id\|all>`、`--enable <id\|all>` 調整停用清單後立即更新 | 只讀登記檔，沒有指定底稿的參數 |

更新流程：

```text
lock --> export --> compose + allowlist --> copy base to staging --> add feed/events.json
     --> leak scan --> wrangler deploy --> verify public URL --> log --> remove old deployments
```

- 複製前重算底稿 digest，不符就停止並列出差異檔案。底稿本身含 `feed/` 也拒絕，因為事件不應混入保存的網站輸出。
- 暫存資料夾完成後，除 `feed/events.json` 外的檔案清單與雜湊必須與底稿相同，再交給 wrangler。
- 登記的底稿沒有事件頁時（回復到舊版輸出），`public-site-deploy` 不放事件檔，每日更新記為 `skipped`。
- 仍有啟用來源而 `reported` 為空時失敗。傳聞可以是空的。
- `--disable` 使用上一次的 `export.json`，不啟動容器，也不受回退期間與部署防護限制，只要求部署目錄與 lock。沒有可用的 `export.json`，或扣除後沒有任何報導時，輸出 `paused` 檔：讓已停用的來源留在公開網站上，比暫停提供更糟。其餘動作沿用 `production()`，回退期間拒絕，與 `public-snapshot` 一致。

替代方案是每日重新匯出快照並建置整站。這會把尚未同意公開的研究與程式一起帶出去，也需要每天跑一次耗記憶體的 Next.js 建置。

### D6. 部署工具與憑證

- `tools/wrangler/package.json` 與 lockfile 鎖定版本，只在部署目錄 `npm ci`。不放進根目錄 `package.json`，避免每個 worktree 都安裝一份。替代方案 `npx wrangler@4` 每天可能抓到未審過的新版本，且執行時帶著憑證。
- `.env.public-site` 含 `CLOUDFLARE_API_TOKEN` 與 `CLOUDFLARE_ACCOUNT_ID`，由維護者自行建立。`.gitignore` 的 `.env.*` 已涵蓋。值只放進 wrangler 子程序的環境變數，不進命令列、Compose 或紀錄；輸出一律經 `redact()`。
- 子程序設定 `WRANGLER_OUTPUT_FILE_PATH` 取得結構化的部署結果，並設定 `WRANGLER_SEND_METRICS=false`。部署 ID 以該檔為準，不解析畫面文字。
- 目標固定為專案 `industryflow`、分支 `main`，寫在程式內，不提供參數。

### D7. 核對與撤下舊部署

部署後讀取正式網址與該次部署的獨立網址，比對 `feed/events.json` 的 SHA-256，最多重試約 5 分鐘。`public-site-deploy` 另外比對 `_next/static/<buildId>/_buildManifest.js`，因為只換程式時事件檔可能相同。正式網址不符時記為失敗，不撤下任何部署，也不登記新底稿。

核對成功後，撤下紀錄中所有較早的部署，只留目前這一份。回復靠重新部署保存的 `-site`，不靠 Cloudflare 上的舊部署，所以不需要多留；停用來源後也不會有舊網址殘留。撤下失敗時留在待撤清單，下次執行重試，當天已更新而略過時也會重試。維護者已手動撤下的部署視為完成。

刪除對象只來自本流程的紀錄。`wrangler pages deployment list` 只用來列出不屬於本流程的部署供維護者判斷，不自動刪除。第一次使用前的手動部署依既有的公開切換步驟處理，它們沒有事件內容。

### D8. 每日排程

Windows 工作 `IndustryFlow Public Events Update`：每天 07:30 起每 2 小時執行到 21:30，單次上限 1 小時，同時只跑一份，只在維護者登入時執行。當天（台北時間）已用目前的停用清單成功更新，就記一筆 `skipped` 後結束；停用清單已改但那次部署失敗時，不算已更新。等 lock 最多 30 分鐘，與備份相同；07:30 避開 03:30 備份。

選擇重試而非單一時段，是因為服務要等維護者啟動 Docker Desktop。替代方案是放進 Prefect 排程，但部署憑證就得進容器，違反憑證隔離。

`research_lab.py status` 增加公開網站區塊：底稿版本、最近一次成功與失敗、停用來源、待撤部署數。

### D9. 公開版事件頁

- 新增 `frontend/public-app/events/page.tsx`。`build-static.mjs` 先移除 `EXCLUDED`，再把 `public-app/` 疊上去，所以本機服務沒有這個頁面，公開版也沒有本機事件頁的程式。建置後確認 `events.html` 存在、`events/` 底下沒有詳情頁，其餘排除檢查不變。
- 元件 `PublicEvents.tsx` 同時服務兩個分頁：`/events` 與 `/events?view=observations`。沿用 `EventTabs` 的外觀與名稱，連結改為公開版網址。
- 列表依日期新到舊，每次顯示 30 則，「載入更多」續讀。「環節或題材」篩選寫入 `?entity=<id>`，切換分頁時保留。選項取兩組事件實際出現的環節與題材。
- 返回清單時回到原閱讀位置：已載入的則數寫入 `?shown=<n>`（取代目前的瀏覽紀錄，不新增一筆），讀過的事件檔在同一次瀏覽期間留在記憶體，返回時立即顯示，再重新讀取一次。重新讀到的內容取代舊的，所以停用來源仍會生效；重新讀取失敗時保留已讀到的內容。
- 站內連結使用既有的導覽網址函式。環節直接連到產業地圖，不經 `/next` 轉址，避免轉址蓋過讀者的返回。事件檔的 `release_id` 與建置時的版本不同時，分類只顯示文字，不做成連結。
- 狀態分四種：讀取失敗（附重試）、暫停提供、篩選後無結果、超過 48 小時未更新的提示。過時以讀者裝置時間與 `as_of` 比較。
- `/next?view=observations` 在公開版轉到傳聞分頁。`Shell.tsx` 的公開版導覽只排除「收藏」。

替代方案是在 `app/events/page.tsx` 用 `PUBLIC_SNAPSHOT` 分支。該頁依賴 `/api/events`、`/api/industries` 等本機端點，放在同一檔會讓公開版帶著私人讀取程式。

### D10. 測試與演練

- `public_site.py` 的外部呼叫（容器、wrangler、HTTP）由參數注入，單元測試用替身涵蓋每一步失敗的情況。
- `serve-static.mjs` 增加 `--feed <folder>`，把事件檔疊在 `out` 上，讓保存的輸出維持不含 `feed/`，並套用 `_headers` 的 `/feed/*` 快取規則供測試核對。
- `research_drill.py` 新增 `public-events --site <folder>`：以演練資料庫走一次正式的發布流程，最後一步寫到 `.work/research-drill/public-events/site` 供本機瀏覽，取代 Cloudflare。`--disable <id|all>` 以上一次的結果演練停用。它不讀 `.env.public-site`，也不呼叫 wrangler。

Pages 部署沒有試跑模式，所以合併前不碰 Cloudflare。

## Risks / Trade-offs

- [媒體沒有明文允許標題與連結] → 不放摘錄；逐一來源核准；停用不依賴 Docker，並同時撤下舊部署。這是維護者已接受的風險。
- [標題被誤判為報導或傳聞] → 分類規則不變，頁面說明由規則自動產生；傳聞逐則標示。誤判來源可先停用。
- [Pages token 的權限是帳號層級，文件沒有說明能否限定單一專案] → 只給 Cloudflare Pages Edit，不給其他權限；目標專案寫死；外洩時由維護者在 Cloudflare 撤銷。
- [主機或 Docker 連續多天沒開] → 頁面顯示更新時間與過時提示，不會假裝是最新。
- [每日自動部署讓公開網站多一條變更路徑] → 沒有更換底稿的參數，部署前後都比對雜湊，`AGENTS.md` 的例外只寫這一個指令。
- [搜尋引擎或第三方仍可能快取已停用來源的標題] → 只能處理自己可控的網址；文件寫明這個限制。
- [每次更新都上傳整個資料夾的清單] → wrangler 只上傳內容有變的檔案，預期每次約一個檔案；首次執行時記錄耗時。
- [第一版的「官方與報導」實際上只有媒體報導] → 每則標示來源與性質；分頁名稱與本機服務一致，官方來源核准後不必改版。

## Migration Plan

1. 合併後部署正式服務，讓 API image 含 `app.public_events`。不需要資料庫遷移。
2. 維護者在 Cloudflare 建立 token，自行寫入部署目錄的 `.env.public-site`。在 `tools/wrangler/` 執行 `npm ci`。
3. 以公開網站目前的研究版本重新匯出快照、建置、執行 parity，保存 `-site`。
4. 徵得維護者同意後執行 `public-site-deploy`，抽查公開網址，撤下先前手動建立的部署。
5. 手動執行一次 `public-events-update`，確認結果後，再徵得同意建立工作排程。

回復：

- 只有事件有問題：`public-events-update --disable all`，其餘頁面不變。
- 整站有問題：`public-site-deploy --site <先前保存的 -site>`。
- 停止自動更新：停用工作排程，網站保留最後一次內容，48 小時後出現過時提示。

## Open Questions

- 是否在公開頁提供讓來源方要求移除的聯絡方式。需要維護者先決定可公開的聯絡管道；不影響本 change 的資料格式與流程。
