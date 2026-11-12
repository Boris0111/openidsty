# Proposal

## Why

2026-11-06，ABF 演練未通過。產品頁另畫一條從 GPU 到雲端的「供應鏈位置」，與既有應用的封裝步驟並列，製程、供應商與重複聲明也占滿同一頁。Boris 選定「製程獨立詳頁」及緊湊的四階段、十一道工序 ABF 線框，作為下一輪實作與複驗基準。

產品摘要沿用應用頁的步驟位置，呈現產品用途、可展開的實體結構與歷史交期。需要查材料、加工或供應商的讀者從摘要進入詳頁。ABF 複驗通過後，才將共用版型套用至 HBM、伺服器 PCB、光模組與冷板。

### 已確認的研究範圍

- 五個產品沿用同一套閱讀方式，伺服器 PCB 的高速 CCL 以產品引用呈現。
- 供應商沿用地圖公司 ID；其餘以名稱與代號列為候選。資料來源優先採公司、技術定義者與標準組織的公開文件。
- ABF 週報只有參考圖，S1–S16 原表不可得。數字只引用免費可讀的當期原文，引用媒體轉述時明列歸屬，無法核實者保留研究缺口。
- 供應狀態由 Boris 判讀，附期別與來源，隨研究版本發布。每週自動擷取另案處理。

## What Changes

- **Schema**：產品新增選填的 `spec-diagram` 區塊，包含四部分：
  - 資料截至日；
  - 產品在實體結構中的接入說明（產業位置另取應用的 flow-steps）；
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
- **產品摘要**：只用既有應用步驟標示產業位置。實體結構、交期依據與詳細研究按需展開。ABF 成品採 TrendForce 001（2026-09-14）的 48–56 週／均衡 12 週。
- **製程獨立詳頁**：可直接連結指定工序並返回同版本產品頁。直接顯示一個工序的用途、材料設備與候選供應商。可循序前後閱讀，或打開按階段分組的目錄跳讀。來源及待核對事項收在各工序的註記。

- **官方來源優先**：
  - 實體接入方式與結構各自引用依據。有官方產品圖、結構說明或 roadmap 時以官方為準，並標明所示的產品世代或平台。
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
  - 產品摘要、獨立製程詳頁與手機閱讀；
  - 反向連結。

### Modified Capabilities

- `industry-explorer`：「供應鏈頁一致呈現」改為：
  - 完整供應鏈圖解仍只在供應鏈頁顯示。
  - 產品頁可以另外顯示該產品自己的規格圖解。
  - 產業位置由既有應用步驟唯一決定。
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
  - **不新增前端套件**：製程詳頁使用原生收合目錄與同版本連結。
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
