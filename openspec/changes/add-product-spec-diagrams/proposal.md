# Proposal

## Why

Boris 在 11/1 週報「封裝基板原理與供應鏈圖解」為 ABF 載板做了三張圖，希望網站的產品頁也能做到同樣的「產品規格圖解」，並套用到其他 AI 供應鏈產品：

1. 產品在「晶片 → 雲端」鏈上的哪一步接入。
2. 實體剖面與分層。
3. 製程樹：上游原料 → 材料 → 中間材 → 製程（掛設備）→ 成品。每個節點列出供應商（台廠銅色），並以紅黃標示交期吃緊程度。倍數＝目前交期 ÷ 正常交期，附 S 編號來源與「資料截至」日期。

目前的網站做不到：

- 產品頁只有定義、供應鏈步驟條、「有產品證據的公司」（只列名稱，台廠沒有區分），以及 depth-1 關係圖。
- 全站圖解都是手繪 SVG，而且只有術語頁能掛。沒有任何結構化的製程、BOM 或交期欄位。
- `product-abf-substrate.md` 沒有任何主張。上游約 45 家材料與設備供應商都不在地圖裡。
- 三條既有規則和這個需求衝突：
  - AGENTS.md 與 `industry-map/README.md` 寫「地圖不承載動態資訊」。
  - industry-explorer spec 規定「只有供應鏈頁顯示完整圖解」。
  - 公開快照的公開清單沒有這類內容。

### Boris 的決定（2026-11-04、11-05）

| 項目 | 決定 |
|---|---|
| 交期資料 | 寫成**有日期、有來源的研究主張**，隨研究版本發布，公開版也看得到。圖上標「資料截至」日期。紅黃燈由 Boris 判定後寫入 |
| 範圍 | **一次做五個產品**：ABF 載板、HBM 堆疊、伺服器 PCB（含高速 CCL）、光模組、冷板 |
| 供應商 | **圖上只寫名稱與代號**，不新建公司頁。已在地圖裡的公司（例如欣興、Ibiden）以公司 ID 連結 |
| 來源 | ABF 以週報 S1–S16 為起點。付費或不能公開閱讀的來源，改找免費轉述；仍找不到就列為缺口。其他四個產品在 apply 時查免費來源，查不到交期的節點顯示「無交期數字」 |
| 來源起點改變（11-05） | 手邊沒有週報。改以 TrendForce 新聞稿、SemiAnalysis 免費文章，以及引述 JPM、Goldman Sachs、BofA、Morgan Stanley 等券商報告的免費媒體報導為起點。券商報告原文讀不到、也不能轉載，所以不登錄 |
| 官方資料優先（11-05） | 公司官方公告的產品圖或 roadmap（例如 TSMC、NVIDIA）**以此為準**：供應鏈位置與結構依官方繪製並引用。週報附圖、媒體或其他第三方說法與官方不一致時，以官方為準 |

## What Changes

- **Schema**：產品新增選填的 `spec-diagram` 區塊，包含四部分：
  - 資料截至日；
  - 供應鏈位置；
  - 結構圖資產；
  - 製程樹：stage、節點、`feeds` 連線、供應商、設備、供應狀態、主張引用。

  沒有這個區塊的產品照舊有效。`industry-map/README.md` 新增一節定義這些欄位。
- **規則修訂**：AGENTS.md 與 README 的「地圖不承載動態資訊」加上一個例外：
  - 規格圖解的供應狀態可以寫，但必須是有日期、有來源的研究主張，並標示資料截至日。
  - `kpis`／`signals` 仍只記錄「要看什麼」。
- **驗證器**：`scripts/research_schema.py` 檢查以下各項：
  - 製程樹無環，且只有一個成品節點。
  - 連線不往前面的 stage 走。
  - 供應商只能二擇一：公司引用，或名稱與代號的文字。
  - 文字供應商的代號如果已屬於地圖公司，就拒絕，要求改用公司引用。
  - 供應狀態必須引用同檔主張，主張的查核日不得晚於資料截至日。
  - 結構圖資產必須存在且成對。
- **後端**：產品 detail 回應新增 `spec_diagram`：
  - 公司引用解析為名稱與上市代號。
  - 主張依出現順序編成 S1、S2…，組成來源清單。
  - 倍數由正常與目前交期的數字算出。
  - 產品頁與公司頁另外回傳「出現在哪些規格圖解」。
- **產品頁**：同一版型呈現三段，依序為供應鏈位置 → 實體結構 → 製程與供應商。
  - 每段都有可分享的深連結。
  - 附圖例：越紅越卡、台廠銅色、倍數定義。
  - 顯示資料截至日；超過 60 天提示交期可能已變動。
  - 製程樹另有等價的文字清單，可用鍵盤操作，手機寬度不水平溢出。
- **官方來源優先**：
  - 供應鏈位置與實體結構各自引用依據。有官方產品圖、結構說明或 roadmap 時以官方為準，並標明所示的產品世代或平台。
  - 沒有官方資料時，以缺口寫明查過哪些官方來源。
  - roadmap 上的項目標示為規劃，不呈現為已量產。
  - 官方文件登錄在 `technical-documents.yaml`，引用固定到版本與章節。
  - 官方圖片沒有使用權時不直接放上網站，改為原創重繪並連到原文。
- **公開快照**：規格圖解及其有日期的供應狀態列入公開內容。它是研究主張，不是題材指標數值。
- **內容**：
  - 五個產品各寫一份規格圖解，含主張、來源登錄與結構 SVG（ABF 兩張，其餘各一張）。
  - ABF 先做。Boris 在演練環境對照附圖驗收後，才做其餘四個。

## Capabilities

### New Capabilities

- `product-spec-diagrams`：產品規格圖解的資料規則與閱讀呈現，包括：
  - 製程樹結構；
  - 供應商身分的兩種寫法；
  - 有日期的供應狀態與倍數；
  - S 編號來源；
  - 位置與結構以官方產品圖、roadmap 為準；
  - 三段版型、文字等價與手機閱讀；
  - 反向連結。

### Modified Capabilities

- `industry-explorer`：「供應鏈頁一致呈現」改為：
  - 完整供應鏈圖解仍只在供應鏈頁顯示。
  - 產品頁可以另外顯示該產品自己的規格圖解。
  - 頂端的供應鏈位置列維持不變。
- `public-research-snapshot`：「公開內容限於已發布研究結構」的公開清單加入產品規格圖解，含有日期的供應狀態，並說明它與題材指標數值的差別。

## Impact

- **Schema 與驗證**：
  - `industry-map/README.md`、`AGENTS.md`。
  - `scripts/research_schema.py` 新增 `spec_diagram()`，由 `validate_research()` 呼叫。
  - `tests/test_research_schema.py`。
- **後端**：
  - `backend/app/research_v2.py`：`detail_payload()` 的欄位白名單與新的 resolver。
  - `backend/tests/test_research_v2.py`。
  - **不新增資料表或 migration**：frontmatter 已整份存在 `entity_snapshots.data` JSONB，主張已存在 `research_claims`。
  - 不新增 API 路徑。
- **前端**：
  - 新元件 `frontend/components/ProductSpecDiagram.tsx`，由 `ResearchExplorer` 的產品頁與公司頁使用。
  - 沿用 `ResearchIllustrations`、`ResearchCitation` 與 `ResearchChain` 的樣式。
  - 型別放 `frontend/lib/research-api.ts`，樣式放 `app/next/research.css`。
  - 新增 offline e2e。
  - **不新增前端套件**：製程樹用 HTML 卡片加 SVG 連線，不用 Cytoscape。
- **公開快照**：
  - 沒有新路徑，內容隨產品 detail 匯出。
  - `tests/static/fixture-snapshot.ts` 加一份規格圖解，讓 static crawl 覆蓋到。
  - `docs/public-snapshot.md` 更新公開清單。
- **內容**：
  - 五個產品檔。
  - `industry-map/sources.yaml` 新增來源。
  - `industry-map/technical-documents.yaml` 新增官方產品圖、結構說明與 roadmap 文件。
  - `industry-map/assets/` 與 `research-assets.yaml` 新增約 6 對 desktop／mobile SVG。
- **營運**：
  - 實機驗證依 AGENTS.md 從本 change 的 worktree 在演練環境進行（`scripts/research_drill.py`）。
  - merge 後由 Boris 從部署目錄部署、發布研究版本；公開部署前先徵得同意。
- **不在範圍內**：
  - 為圖上的供應商建公司頁，或讓它們進入搜尋、公司比較與事件影響遍歷（Boris 選擇只寫名稱與代號）。
  - 交期的自動擷取或資料庫時序觀測。
  - 跨產品共用的節點庫：同一材料出現在多棵樹時各自維護，驗證器不檢查跨樹一致性。
  - 匯出週報用的圖檔。
  - 五個產品以外的規格圖解：之後各自開 change。
