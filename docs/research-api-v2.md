# 新研究讀取 API

Legacy `/api/*` 與新版 `/api/v2/*` 並存。新版使用獨立 reader pool、repeatable-read／read-only transaction；每次先選一個 published release，再將所有 SQL 固定在該版。沒有研究 head 時回 503，不回傳看似成功的空地圖。草稿及 ready／preparing release 不可透過 query parameter 取得。

| GET 路徑 | 行為 |
|---|---|
| `/api/v2/manifest` | active release、schema、published_at、generation、reader_profile；no-store |
| `/api/v2/catalog` | 應用／環節／角色／題材／產品／術語／研究分類，可分頁；分類邊最多 400，超限明示 links_truncated |
| `/api/v2/atlas` | 供應鏈分層總覽：一次回傳全部層級、分組、產品詞條與代表公司，供入口的圖鑑與公司地圖使用。欄位見下方「分層總覽」。固定 release 時長快取 |
| `/api/v2/chains` | 每個應用視為一條供應鏈，回傳 id、名稱、摘要、`question`、步驟標籤、所屬環節與圖解資產（最多 200 筆）；可用 `segment=segment-…` 篩選，格式不符回 422。固定 release 時與目錄一樣長快取 |
| `/api/v2/{companies,products,themes,concepts,research,applications,roles,segments}` | 目錄；limit 預設 50、最大 100，回 items／next_cursor／has_more；不依賴搜尋才找到物件 |
| 上列清單加 `/{entity_id}` | 中文名、全文、研究條件、主張與來源、相關分類；沒有來源維護設定、raw payload 或技術待核對佇列。`products` 只供資料讀取與編輯預覽，讀者網站沒有產品頁：`/next?focus=product-…` 會轉到總覽的該詞條 `/next?entry=product-…` |
| `/api/v2/resolve?kind=company&key=3324.TW` | 穩定 ID／舊 ticker／PRIVATE／舊環節與題材 ID；未知 404，多候選 409，禁止按名稱相近自動合併 |
| `/api/v2/documents/{id}/revisions/{revision_id}` | 只讀被已發布研究引用的固定版本；回原 URL、文件性質、定位與必要摘錄，來源失效也保留已發布內容 |

除 manifest 外皆接受 `release_id=<UUID>`；省略只在請求開始時取 active release。每個成功回應為 `{release_id,schema_version,data}`，讀者頁應保存這個 release_id 後再請求其他物件，避免混版。

首次啟用 `concept-v1` 後，所有 `legacy` 固定版本都回 HTTP 410、`release-retired` 與 `Cache-Control: no-store`。此判斷先於 ETag 驗證，涵蓋搜尋、圖、文件引用、資產、事件與收藏更新。未知或尚未發布的版本回 404。仍可讀的固定概念版可在內容相同時回 304。取得新版入口請讀 manifest。

清單可以 `market=TW`、`role=role-...` 或 `category=...` 篩選。公司市場依 listing，未上市公司不捏造市場；role 同時支援 offering、該角色產品的產業列名與既有 segment 基本索引，category 經分類子樹查詢，公司也納入 offering 的 role／product 位於該子樹，或被子樹內產品列為產業列名的項目。能力對應不代表具名交易。Cursor 綁定 release／collection／篩選；條件改變回 409，格式錯誤或 limit 超額回 422。SQL 使用索引、LIMIT 與參數綁定，不將完整名單載到 Python 後再篩選。

## 代表公司

供應鏈頁、總覽、角色頁、公司頁與公司目錄的角色篩選都使用同一條合併規則（`research_v2.product_companies`）：

- 合併同版產品的產業列名（`listed-companies`）與供應能力（`offerings`），同一產品內依公司 ID 去重。
- 先依列名的撰寫順序，再接只有能力證據的公司，依 ID 排序。
- `role` 優先用列名的角色；沒有時用該公司在產品所屬環節的既有角色描述，再沒有則用供應角色名稱。

讀者回應不含列名的來源、網址與查核日期，也不標示公司來自哪一類。關係圖、能力關聯與影響推導只讀 `offerings`，列名不會產生連線。

產品與角色詳情的 `representative_companies` 為 `{items,truncated}`：

- **產品**：每筆為 `{id,name,role}`。
- **角色**：每筆為 `{id,name,products}`，產品為 `{id,name,role,claim_refs}`。`claim_refs` 可在同版詳情查閱；只有列名時為空陣列。最多 100 家，超過時 `truncated` 為 true，可用角色條件查公司目錄。

## 分層總覽

`GET /api/v2/atlas?release_id=<UUID>` 的 `data`：

- **`layers`**：每個應用一層，依 `order` 排序。欄位為 `id`、`order`、`name`（層名）、`title`（應用名稱）、`question`、`summary`、`industry`（`ai-server`／`semiconductor`／null）、`steps`（步驟標籤）與 `groups`。任一所屬環節為 AI 伺服器時，`industry` 就是 `ai-server`。
- **`layers[].groups`**：有產品的流程步驟，依序為 `{label,note,products}`。未列入步驟的產品放在最後一組，`label` 為 null。
- **詞條**：`{id,name,name_en,level,summary,plain,definition,why,watch,companies}`，`companies` 為 `{id,name,role}`。供應鏈頁的 `chain` 使用同一形狀。
- **`companies`**：本回應出現的公司，欄位為 `{id,name,aliases,listings}`，供瀏覽器端搜尋與市場篩選。

沒有層級欄位的版本仍可讀取：應用依 ID 排序，`order` 為 null，`name` 使用應用名稱；沒有撰寫的詞條欄位為 null 或空陣列。查詢數固定，不隨產品數增加。

詳情另含 `legacy_return: {url,label} | null`：由同一 release 的分類祖先找到既有 segment，提供中文返回標籤及本站地圖 layer／segment URL；無對應即 null，不按名稱猜測。此欄位不開放 raw mappings 或維護資料。完整閱讀操作見 [讀者導覽](research-navigation.md)。

供應鏈閱讀另有三個欄位，全部取自同一 release：

- **`trail`**：麵包屑。依分類往上，取最近的環節（附地圖 URL）與供應鏈。公司可能跨多條鏈，固定為空陣列。
- **`chain`**：只出現在應用。內容依序為：
  - `question`；
  - 依 `flow-steps` 排列的步驟，每步附產品詞條與代表公司；
  - 未列入步驟的 `other_products`；
  - 應用之下概念的圖解（沒有就是 null）。
- **`chains`**：出現在產品、角色、術語與公司，列出往上可到的供應鏈，每步以 `here` 標出所在位置：
  - 產品看自身；
  - 角色看旗下產品；
  - 公司另列它在該鏈代表的產品，包含產業列名。

步驟、產品詞條與代表公司只描述閱讀順序與產品範圍，不代表公司之間有交易。

固定文件的 revision_id 使用不可變 hash；舊 manifest 的 version key 在同一 published release 內只有一個對應時亦可解析，回應帶正式 revision_id。`latest` 不解析；不能用新版本替代失效的舊引用。未被引用的 manifest 版本與未發布文件不提供讀者存取。

詳情的主張／證據與相關分類各有回應上限，超過時 `truncated=true` 明示；一般研究仍保留完整 Markdown。圖形與搜尋見下方契約；事件與觀察見 [動態讀取 API](research-dynamic-api.md)。收藏更新依後續 task 實作，沒有用空成功回應冒充功能。已完成 release pin、manifest 採用、ETag 及有界的請求合併，見 [版本與快取](research-reading-cache.md)。

詳情的 `related` 同時包含 taxonomy 相鄰項目、作者 `related-ids` 與 `comparisons` 左右對象的中文摘要，最多 100 筆，全部取自同一 release。`content.related_ids`／`content.comparisons` 只保留已解析於該次範圍的引用；沒有對應不能向其他 release 補查或洩漏未發布主體。固定引用的讀者操作見 [內容閱讀](research-content-reading.md)。

錯誤固定 `{code,message,request_id,retryable}`，中文 message 不揭露 SQL、連線或內部例外。歧義另回 candidates。`X-Request-ID` 與錯誤中的 request_id 一致；DB 不可用回 503／retryable=true／Retry-After，與正常無研究資料的情形分開。新錯誤契約不改舊成功 payload。

實際 PostgreSQL 契約命令：`python scripts/research_drill.py pg-check --commit <sha>`。測試包含新舊 API 並存、分頁與篩選、錯誤格式、歧義、未發布拒絕及固定引用。此文件描述讀者介面；已實作 owner 管理介面另見 [登入](research-owner.md)、[草稿](research-drafts.md)、[發布](research-publication.md)、[來源更新](research-source-updates.md)。

## 圖形與影響推導

搜尋使用 `/api/v2/search`，詳細字詞邊界、候選及 SQL 查核見 [research-search](research-search.md)。

`GET /api/v2/graphs?root=company-...&scope=company` 回 typed nodes／edges；scope 為 application／segment／product／company／theme 的閱讀脈絡，省略依 root 決定，role／concept 走 product 脈絡。分類、能力、具名供應、合作、競爭、環節供應與需求回饋分開，保留方向、機制、條件、信心、來源或 claim 引用。候選企業關係預設排除。Offering 只畫 capability，不因產品相容而轉為 named-supply。

depth 預設 1、最大 3；max_nodes 預設 200、最大 500；max_edges 預設 400、最大 1000。每一層及 induced links 皆在 SQL LIMIT 下查詢，BFS 記錄已訪問節點，真實回路不刪除且能終止。達數量或深度界線回 `truncated`／`truncation_reasons`，另給 continue_from 與文字目錄入口，不把結果假裝成全圖。

`GET /api/v2/impact?segment_id=segment-thermal&mode=all` 提供 linear／theme／sibling／all。三者皆保留可閱讀理由及完整 steps，每步標 inference；共同下游的 via 不是具名客戶交易。depth 計推導步驟，題材或 sibling 一步可透過 via 表達實際兩條結構連結。預設 depth=1 就涵蓋液冷經 ODM 找到 PCB 的手足路徑。經不同機制抵達同環節時保留各自理由，但節點只展開一次，避免循環擴張。

Impact 的節點／路徑限制與 graph 相同。來源拓樸最多讀 500 環節及 500 題材，各路徑最多列 100 公司，超過均明示截斷並提供公司清單連結；可繼續分頁閱讀。這些是研究結構路徑，不代表經濟因果或投資受惠已被證實。

## 收藏更新查詢

`POST /api/v2/updates/query` 是讀者端唯一的 POST，沒有副作用，也不保存任何個人清單。Body 為 `{release_id?, items:[{kind, id, seen?}]}`：kind 限 company／product／theme／research，最多 100 個不重複目標，`seen` 是瀏覽器保存的 `{research, values, events}`。回應 `no-store`，每個目標分別回傳研究、數值、事件三個面向；不存在或封存的目標以 `available:false` 逐項回報。Next proxy 只放行這個路徑（64 KiB 上限），私人讀者 gateway 也只放行這一個 POST。完整判定規則見 [此裝置收藏](research-watchlist.md)。
