# 公開研究快照

公開版是一份**不含伺服器**的靜態網站：把一個已發布的研究版本匯出成 JSON 檔，再建置成 HTML。部署到免費 CDN 後，私人研究服務停機時公開版照常可讀。近期事件是快照以外的另一個檔案，見「事件檔」。規格見 `openspec/specs/public-research-snapshot/` 與 `openspec/specs/public-event-feed/`。

## 公開什麼、不公開什麼

| 公開 | 不公開 |
|---|---|
| 產業地圖與環節閱讀 | 事件的內文、摘錄、分類依據片段與事件詳情；未核准來源的事件；事件候選 |
| 核准來源近 60 天事件與傳聞的標題、日期、原文連結與本站分類 | 事件來源的執行狀態與錯誤 |
| 供應鏈分層總覽（產品在此以詞條閱讀）與公司地圖、供應鏈、公司、供應角色、術語、研究頁 | 題材指標數值、判讀版本歷史、產業列名的來源與查核日期 |
| 題材全文、目前判讀與里程碑 | 此裝置收藏與更新檢查 |
| 關係圖、搜尋 | 公司比較、公司對公司連線、資料覆蓋、來源設定與執行狀態 |
| 研究引用的文件出處與摘錄 | 草稿、後台與所有 `/api` |

匯出快照時會刪除以下欄位：
- 舊版環節、題材的 `events`。
- 題材判讀的事件候選與計數、版本指標、`evidence_sources[].runtime`，以及執行期的來源警示（只保留「原文件可讀性待確認」）。
- 技術文件的監測紀錄。
- 關係圖的 `list_url`。

產業列名的來源、網址與查核日期本來就不在讀者 API 內，匯出時不需刪除；外洩掃描會確認快照各檔沒有列名原始欄位，且 `v2/atlas.json` 沒有來源、網址或查核日期。

這些欄位是**刪除**，不是改成空值，所以畫面不會把「沒公開」顯示成「沒有資料」。

每一頁的頁尾都會顯示快照的研究版本日期，並註明「不構成投資建議」。

## 事件檔

公開版的「事件」頁讀 `/feed/events.json`。它不屬於快照，也不放在 `/snapshot/` 底下：快照對應單一研究版本且長期快取，事件檔每天更新，快取 5 分鐘。研究頁面本身仍沒有事件清單。

### 收錄範圍

一則事件同時符合以下條件才會公開：

- 來源在 `data/public-event-sources.yaml` 的 `approved` 清單，且沒有被臨時停用。
- 日期已知（發布日期，沒有時用申報日期），在最近 60 天內，且不晚於匯出當下。
- 不是例行公告。
- 直接對應到至少一個環節或題材，而且該分類存在於公開網站目前的研究版本。只有公司或只有統計背景的事件不收錄。

官方發布與具名報導放在 `reported`，傳聞放在 `observations`。只要有一筆分類連結標為傳聞，整則就只進 `observations`。公開版沒有的環節、題材與公司不會輸出，所以站內連結都能開啟。

### 欄位

下表就是全部欄位。`backend/app/public_events.py` 的允許清單逐層核對，多一個、少一個或值不合規定都不會部署；測試會確認這張表與程式一致。

| 層級 | 欄位 | 說明 |
|---|---|---|
| 檔案 | `schema_version` | 目前為 1 |
| 檔案 | `release_id` | 分類所屬的研究版本 |
| 檔案 | `as_of` | 啟用中的核准來源最近一次成功擷取的時間，不是匯出或部署時間 |
| 檔案 | `window_days` | 收錄天數，60 |
| 檔案 | `paused` | 全部來源停用時為 `true`，此時兩組都是空的 |
| 檔案 | `reported` | 官方發布與具名報導 |
| 檔案 | `observations` | 傳聞 |
| 事件 | `title` | 標題，超過 200 字時截斷 |
| 事件 | `url` | 原文網址，只接受 https |
| 事件 | `source_name` | 來源名稱 |
| 事件 | `source_nature` | `official`、`report` 或 `rumor` |
| 事件 | `published_at` | 發布日期；沒有時為申報日期 |
| 事件 | `published_precision` | `minute`、`day` 或 `unknown` |
| 事件 | `date_semantics` | 日期的意義：`publication`、`report_date`、`activity_date` 或 `unknown` |
| 事件 | `links` | 本站分類的環節、題材與公司 |
| 分類 | `id` | 站內研究頁的 ID |
| 分類 | `kind` | `segment`、`theme` 或 `company` |
| 分類 | `name` | 該研究版本的名稱 |
| 分類 | `relevance` | `direct` 為事件主體，`mention` 為內容提及 |

### 核准來源

核准清單進 Git，新增要經過 PR：

1. 確認來源已在 `industry-map/sources.yaml`，而且事件的網址是讀者可以閱讀的頁面，不是 API 或整包資料。
2. 閱讀該網站的使用條款，在 `approved` 加一筆：`id`、`terms_url`、`checked_at`（查核日期）與 `basis`（公開依據）。條款沒有明文允許時照實寫，由維護者決定是否接受。
3. 暫不公開的來源寫在 `pending`，記錄 `id`、`reason`，有查核資料時附 `links`。
4. 執行 `pytest backend/tests/test_public_events.py`。

沒有登記的來源一律不公開。匯出結果會列出被略過的來源與則數，新來源開始擷取時不會無聲地上線。

## 每次發布研究後的步驟

在部署目錄 `C:\Users\User\industryflow-prod` 執行（[部署與回退](research-deployment.md)），前提是正式研究服務在運行。匯出、`npm ci`、`build:static`、一致性檢查與部署都在部署目錄進行。這些步驟的輸出都被 Git 忽略；若 `git status` 出現未追蹤檔案，下一個正式操作會被防護拒絕。回退期間（運行中的部署紀錄是 `rollback`）`public-snapshot` 會被拒絕，下一次部署後才恢復，因為 legacy 地圖表保留的是較新版本匯入的內容。

```powershell
# 1. 匯出目前發布的版本到 public-snapshot/<release_id>/
#    在一次性的 API 容器裡執行，容器只看得到輸出目錄。
#    容器內外各做一次外洩掃描，任一發現就失敗。
.venv\Scripts\python.exe scripts\research_lab.py public-snapshot

# 2. 建置並驗證：檢查快照內的引用與圖解都存在 → Next.js 靜態輸出 → 寫入 _headers
#    → 外洩掃描 → 逐頁瀏覽每個實體頁。任一失敗都不會留下 frontend/out。
cd frontend
npm run build:static -- --snapshot ../public-snapshot/<release_id>

# 3. 和正式 API 逐一比對搜尋、目錄篩選、resolve、研究詳情、關係圖與分層總覽
node scripts/snapshot-parity.mjs --snapshot ../public-snapshot/<release_id>

# 4. 保存這一版的輸出（public-snapshot/ 不進 Git）。部署、每日更新與回復都用這個資料夾
Copy-Item -Recurse out ..\public-snapshot\<release_id>-site

# 5. 徵得維護者同意後，部署到公開網站（見「部署」）
cd ..
.venv\Scripts\python.exe scripts\research_lab.py public-site-deploy --site public-snapshot\<release_id>-site
```

- **保存後不要再改動這個資料夾**。它是每日更新的底稿，內容不同時每日更新會停止。同一個研究版本因程式更新而重新建置時，另取名稱，例如 `<release_id>-2-site`；目的資料夾已存在時，`Copy-Item` 會把 `out` 複製到它裡面。

- **快照必須含 `v2/atlas.json`**：供應鏈入口的圖鑑與公司地圖都讀這一個檔，搜尋與市場篩選在瀏覽器完成。缺少時步驟 2 會指出缺漏並停止，不留下 `frontend/out`。
- **只要研究有發布，就要重新匯出**。舊版的環節與題材端點不分版本，取的是匯出當下的地圖表。所以匯出前要確認「目前發布的版本」就是要公開的版本。若研究在匯出途中又發布新版，匯出會失敗，重跑即可。

## 部署

輸出目錄 `frontend/out` 是純靜態檔案，附有 `_headers`：

- **全站**：安全標頭與 CSP。
- **`/_next/static/*`、`/snapshot/*`**：長期快取。
- **圖解**：加上 sandbox CSP。

- **`/feed/*`**：事件檔，快取 5 分鐘。

快照放在 `/snapshot/<release_id>/` 底下，新舊版本的路徑不同，所以部署是原子切換。`_headers` 一條規則只能有一個 `*`：Cloudflare Pages 不認得 `/snapshot/*/assets/*` 這種寫法，圖解的 sandbox 規則因此用 `/snapshot/:release/assets/*`。

公開網站是 Cloudflare Pages 免費方案的專案 `industryflow`，網址 `https://industryflow.pages.dev`。部署只用下面兩個動作，不直接執行 wrangler。專案與分支寫在 `scripts/public_site.py`，沒有參數可以改。

| 動作 | 做什麼 | 誰執行 |
|---|---|---|
| `public-site-deploy --site <資料夾>` | 部署整個網站與當下的事件，核對成功後登記成底稿 | 維護者同意後，每次明確執行 |
| `public-events-update` | 底稿不變，只換事件檔 | 每日排程；也可手動執行 |

兩者都在部署目錄執行，並經過 [防護](research-deployment.md#防護)。每次執行依序：

1. 以運行中的 API image 匯出事件到 `public-snapshot/events/export.json`。
2. 扣除停用的來源，組成事件檔，逐層核對允許清單。
3. 確認底稿與登記的內容相同，複製到 `public-snapshot/events/site`，加上事件檔，再做一次外洩掃描。
4. 以鎖定版本的 wrangler 部署。只上傳內容有變的檔案。
5. 讀取該次部署的網址與正式網址，內容相符才算成功。最多等約 5 分鐘。
6. 撤下紀錄中較早的部署，停用的來源才不會留在舊網址上。撤不掉的留待下次重試。

任一步失敗都不會登記新底稿，也不會撤下現有部署。第 4 步之前失敗時，公開網站完全不變；第 5 步失敗時，新內容可能已經上線，重新執行同一個指令即可。

**第一次公開部署前**，維護者要確認四件事：

- 主機帳號與專案名稱。
- 「每次發布研究後的步驟」的步驟 2、3 都通過。
- 外洩掃描沒有發現。
- 接受「公開後可能被快取或索引」。

### 安裝與憑證（只做一次）

由維護者自行操作，token 不貼進對話、issue 或 commit。

1. 在部署目錄安裝鎖定版本的 wrangler。`tools/wrangler/package-lock.json` 更新後要再執行一次，版本不符時兩個動作都會拒絕。

   ```powershell
   cd C:\Users\User\industryflow-prod\tools\wrangler
   npm ci
   ```

2. 在 Cloudflare 建立 custom API token，權限只給 `Account`／`Cloudflare Pages`／`Edit`，Account Resources 只選這個帳號。這是帳號層級的權限，能否限定單一專案 needs verification。
3. 在部署目錄建立 `.env.public-site`，兩行，不加引號：

   ```text
   CLOUDFLARE_API_TOKEN=<token>
   CLOUDFLARE_ACCOUNT_ID=<account id>
   ```

這個檔案被 Git 忽略，也不在備份內。兩個值只放進 wrangler 子程序的環境變數，不進命令列、容器或紀錄。`research_lab.py check` 與 `status` 都不讀它。token 外洩時在 Cloudflare 撤銷，建立新的再改這個檔案。

### 每日更新事件

手動執行一次：

```powershell
cd C:\Users\User\industryflow-prod
.venv\Scripts\python.exe scripts\research_lab.py public-events-update
```

當天（台北時間）已成功更新過時，只記一筆 `skipped`，不重複部署。登記的底稿沒有事件頁時也記為 `skipped`。

手動執行成功後，徵得維護者同意再建立 Windows 工作。它每天 07:30 到 21:30 每 2 小時執行一次，因為正式服務要等維護者開啟 Docker Desktop；只在登入時執行，單次最多 1 小時，同時只跑一份：

```powershell
$action = New-ScheduledTaskAction -Execute C:\Users\User\industryflow-prod\.venv\Scripts\python.exe `
  -Argument 'C:\Users\User\industryflow-prod\scripts\research_lab.py public-events-update' `
  -WorkingDirectory C:\Users\User\industryflow-prod
$triggers = foreach ($hour in 7, 9, 11, 13, 15, 17, 19, 21) { New-ScheduledTaskTrigger -Daily -At ("{0:00}:30" -f $hour) }
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 1) `
  -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "IndustryFlow Public Events Update" -Action $action -Trigger $triggers -Settings $settings
```

暫停、恢復與移除：

```powershell
Disable-ScheduledTask -TaskName "IndustryFlow Public Events Update"
Enable-ScheduledTask -TaskName "IndustryFlow Public Events Update"
Unregister-ScheduledTask -TaskName "IndustryFlow Public Events Update"
```

停止更新後，網站保留最後一次的事件；超過 48 小時，事件頁會顯示資料可能過時。

查看結果用 `research_lab.py status` 的 `public_site`：目前底稿、最近一次成功與失敗、停用的來源，以及還沒撤下的部署數。它只讀本機紀錄，不連線到 Cloudflare。每次執行的完整紀錄在 `deployments/public-events-log.jsonl`；其中 `other_deployments` 是不屬於這個流程的部署，程式不會刪除，由維護者判斷。

### 停用與恢復來源

```powershell
.venv\Scripts\python.exe scripts\research_lab.py public-events-update --disable <source-id>
.venv\Scripts\python.exe scripts\research_lab.py public-events-update --disable all
.venv\Scripts\python.exe scripts\research_lab.py public-events-update --enable <source-id>
.venv\Scripts\python.exe scripts\research_lab.py public-events-update --enable all
```

- **停用**：用上一次匯出的事件重新組成，所以 Docker 沒開、正式服務停止或回退期間都能執行。它先保存停用清單，再更新網站。訊息顯示「公開網站還沒更新」時，事件仍在公開網站上，排除問題後重新執行同一個指令。
- **來源 ID** 以 `data/public-event-sources.yaml` 的 `approved` 為準，一次停用一個。同一個網站可能有多個 ID：科技新報要求移除時，`technews-semiconductor`、`technews-components`、`technews-server`、`technews-energy` 四個都要停用。
- **全部停用**：事件頁顯示暫停提供，其餘頁面不變。`--enable all` 會清空停用清單，先前單獨停用的來源也會恢復。
- **恢復**：會重新匯出事件，需要正式服務在運行。只能恢復核准清單內的來源。
- **永久移除來源**：先停用，再經 PR 從 `data/public-event-sources.yaml` 的 `approved` 移除。核准清單包在 API image 內，新增或移除都要部署正式服務後才生效。

停用只能移除自己網址上的內容。搜尋引擎與第三方快取要另外申請移除。

### 部署後抽查

`public-site-deploy` 只核對事件檔與 build 標記，畫面仍由人在公開網址檢查：

- 地圖、公司、角色、題材與搜尋都能讀。
- 事件頁兩個分頁都有內容，更新時間正確，站內分類與原文連結都能開啟。
- 開發者工具的網路分頁沒有 `/api` 請求。
- `curl -I https://<網址>/` 有 `X-Content-Type-Options`、`Content-Security-Policy`。
- `curl -I https://<網址>/_next/static/...` 帶有 `immutable`。
- `curl -I https://<網址>/feed/events.json` 的 `Cache-Control` 是 `public, max-age=300`。

## 回復

依問題的範圍選擇，都不影響私人研究服務：

- **只有事件有問題**：`public-events-update --disable <source-id>` 或 `--disable all`，其餘頁面不變。
- **整個網站有問題**：重新部署前一份保存的輸出，它同時成為新的底稿：

  ```powershell
  .venv\Scripts\python.exe scripts\research_lab.py public-site-deploy --site public-snapshot\<前一份>-site
  ```

  加入事件頁之前保存的輸出沒有事件頁，部署後網站不含事件，每日更新記為 `skipped`。2026-11 縮小公開範圍之前保存的輸出（`22cda728…-site`、`a5df290c…-site`）過不了現在的外洩掃描，不能重新部署。
- **要回到前一個研究版本，但沒有保存的輸出**：對該版本的快照重新執行步驟 2 到 5。加入分層總覽之前匯出的快照沒有 `v2/atlas.json`，不能用新程式重建。
- **正式服務在回退期間**：`public-site-deploy`、每日更新與 `--enable` 都會拒絕，只有 `--disable` 可用。若回退到還沒有這兩個動作的版本，連 `--disable` 也沒有，要撤下內容時由維護者在 Cloudflare 儀表板處理。

## 程式位置

- **事件檔**：`backend/app/public_events.py`（收錄條件、允許清單、匯出）、`data/public-event-sources.yaml`。
- **部署與每日更新**：`scripts/public_site.py`，由 `scripts/research_lab.py` 呼叫；wrangler 版本在 `tools/wrangler/`。
- **匯出**：`backend/app/public_snapshot.py`。路由表與 `frontend/lib/snapshot-routes.ts` 共用測試案例 `frontend/tests/static/route-cases.json`。
- **前端轉接**：
  - `frontend/lib/reader-fetch.ts`：公開版讀快照，app 照舊打 API。
  - `frontend/lib/public-snapshot.ts`：建置期開關 `NEXT_PUBLIC_SNAPSHOT_RELEASE`。
  - `frontend/public-app/`：只有公開版才有的頁面，建置時疊在 `app/` 上；事件頁的元件是 `frontend/components/PublicEvents.tsx`。
- **建置與驗證**：
  - `frontend/scripts/build-static.mjs`
  - `frontend/scripts/snapshot-references.mjs`：必要檔案、圖解與引用是否齊全。
  - `frontend/scripts/segment-files.mjs`：把 Next.js 在 Windows 放進子資料夾的預先讀取檔，移回瀏覽器要求的檔名（[vercel/next.js#85374](https://github.com/vercel/next.js/issues/85374)）。檔名本來就正確時不做任何事，上游修正後可以移除。
  - `frontend/scripts/serve-static.mjs`：本機瀏覽輸出；`--feed <資料夾>` 疊上事件檔。
  - `frontend/tests/static/`
  - `frontend/scripts/snapshot-parity.mjs`
- **CI**：以 `frontend/tests/static/fixture-snapshot.ts` 的合成快照建置公開版，並跑靜態頁面測試。


## 首次概念版公開切換

部署前記錄站方仍可管理的舊部署網址與自訂網域，保存可回復的概念版輸出。部署後先測試新版公司、角色與來源連結，再以舊固定版本 URL 核對新版導覽。確認 `/compare` 回 404，`/next?view=compare` 顯示未知檢視。撤下舊部署並清除管理範圍內與舊部署相關的 CDN 快取，包含舊 HTML、固定研究資料與資產路徑。逐一請求已盤點的 URL，保存狀態碼、部署 ID 與查核時間。
