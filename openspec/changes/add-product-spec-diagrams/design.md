# Design

## Context

動機見 proposal.md「Why」，行為要求見 `specs/product-spec-diagrams/spec.md`。以下只列影響作法的現況（2026-11-04 讀碼）。

**研究內容怎麼進到讀者頁**

- research-v1 的驗證在 `scripts/research_schema.py`，由 `validate_map.py` 的 `main()` 最後呼叫 `validate_research()`。執行順序為 `load` → `companies` → `asset_manifest` → `content` → `relations` → `flows`。
- 應用的 `question`／`flow-steps` 是後來另加的方法 `flows()`（約 441–479 行）：
  - 非應用宣告這兩個欄位就拒絕；
  - 步驟只允許三個鍵；
  - 產品必須在該應用的分類之下。
- 編譯（`backend/app/research_compile.py`）把**整份 frontmatter 存成 `research.entity_snapshots.data` JSONB**，主張另存 `research_claims`／`claim_evidence`。新的 frontmatter 欄位不需要 migration，就會進到每個 release。
- 讀者 detail 由 `backend/app/research_v2.py` 的 `detail_payload()` 組成，`content` 只放白名單欄位（約 248–250 行）。新欄位必須明確加入白名單，否則讀者端讀不到。
- `supply_chain()` 與 `chain_memberships()` 直接讀 JSONB 的 `flow-steps`，沒有自己的資料表。新欄位照這個作法即可。

**前端**

- 產品、應用、術語、公司都由 `/next?focus=<entity-id>` 的 `ResearchExplorer.tsx` 呈現。
- 圖解只有手繪 SVG：成對的 desktop／mobile 資產，由 `ResearchIllustrations.tsx` 輸出 `<picture>`，以 `<img>` 顯示，裡面不能有可點的節點。
- 唯一資料驅動的圖是 Cytoscape 關係圖（`ResearchNetwork.tsx`）。
- 產品頁目前只列「有產品證據的公司」名稱，不分台廠。上市代號只出現在公司頁。

**公開快照**

- `backend/app/public_snapshot.py` 的 `collect()` 對每個實體請求同一份 detail，所以 detail 新增的欄位自動進入快照，不需要新增路徑。
- `FORBIDDEN_KEYS`（`events`、`history`、`runtime`、`last_attempt`、`last_success`、`list_url` 等）與 `"/api/` 字串會讓匯出失敗；`frontend/scripts/snapshot-leaks.mjs` 有同一份清單。

**資產**

- `research-assets.yaml` 登錄資產，`asset_manifest()` 檢查 hash、格式與 SVG 安全規則：不可有 script、`<style>`、foreignObject、事件屬性或外部引用。

## Goals / Non-Goals

**Goals:**

- 一份資料形狀，五個產品通用；之後新增產品只需要寫內容，不需要改程式。
- 所有計算都在後端：倍數、S 編號、公司解析、反向連結。私人服務與公開快照因此拿到完全相同的結果，前端只負責排版。
- 不新增資料表、migration、API 路徑或前端套件。

**Non-Goals:**

- 不在製程樹上做縮放、平移或拖曳。製程樹是排好版的閱讀圖，不是可探索的關係圖。
- 不從製程樹推導事件影響，也不把文字供應商加入三種遍歷。
- 不自動判定紅黃燈。

## Decisions

### D1：資料寫在產品 frontmatter 的 `spec-diagram`

選這裡的理由：

- 主張（`claims`）本來就在同一檔，供應狀態可以直接引用同檔的 claim id。
- 管理頁的編輯器是通用的 frontmatter 編輯，不需要新表單。
- 草稿、驗證、發布、版本還原全部沿用既有流程。

形狀如下，以 ABF 片段為例。這是欄位示意，不是已查核內容：

```yaml
spec-diagram:
  as-of: '2026-10-25'
  position:
    chain:                       # 依序的步驟；一步可以有多個並列項目
      - items:
          - {label: GPU／ASIC 晶片, note: 晶圓代工：台積電, ref: product-ai-gpu-accelerator}
          - {label: HBM 記憶體, note: SK 海力士、三星、美光, ref: product-hbm-stack}
      - items:
          - {label: CoWoS 先進封裝, note: CoW 放上中介層，oS 再接到 ABF 載板, ref: product-2p5d-interposer-package}
      - items: [{label: GPU 封裝成品}]
      - items: [{label: 伺服器主機板, ref: product-server-multilayer-pcb}]
      - items: [{label: AI 伺服器}]
      - items: [{label: 雲端資料中心}]
    enters-at: 2                 # 從 1 起算的步驟序號
    entry-note: 在 oS 這一步接入
    claim-refs: [tsmc-cowos-flow]   # 依據：官方製程說明（D10）
  structure:
    depicts: CoWoS 平台用 ABF 載板示意   # 所示的產品世代或平台
    assets: [asset-abf-cross-section-desktop, asset-abf-cross-section-mobile,
             asset-abf-layers-desktop, asset-abf-layers-mobile]
    claim-refs: [abf-buildup-structure]
  stages:
    - {id: raw, label: 上游原料}
    - {id: material, label: 材料}
    - {id: intermediate, label: 中間材}
    - {id: process, label: 製程（掛上設備）}
    - {id: product, label: 成品}
  nodes:
    - id: glass-yarn
      stage: raw
      kind: material              # material | process | product
      label: 玻纖紗
      note: T 玻璃（低熱膨脹）
      feeds: [glass-cloth]
      suppliers:
        - {name: 日東紡, listing: '3110.T', home: JP}
        - {name: 台玻, listing: '1802.TW', home: TW}
        - {name: AGY, listing: null, home: US}
      claim-refs: [t-glass-suppliers]
      status:
        level: tight              # tight（紅）| strained（黃）| normal
        basis: lead-time          # lead-time | allocation | booked-until
        normal: {low: 8, unit: week}
        current: {low: 30, unit: week, or-more: true}
        summary: 日東紡市占約九成，新產能最快 2027 年中
        claim-refs: [t-glass-lead-time]
    - id: core-build
      stage: process
      kind: process
      label: 核心板製程
      note: 機械鑽孔 → 通孔電鍍 → 塞孔 → 線路成像與蝕刻
      feeds: [abf-substrate]
      equipment:
        - label: 機械鑽孔機
          suppliers: [{name: Via Mechanics, listing: null, home: JP}, {name: 大量, listing: '3167.TW', home: TW}]
          claim-refs: [drilling-suppliers]
    - id: abf-substrate
      stage: product
      kind: product
      label: ABF 載板
      suppliers: [{company: company-4062-t}, {company: company-3037-tw}]
      claim-refs: [abf-makers]
```

欄位規則：

- `claim-refs` 只引用**同檔**的 claim id，所以不需要 `{entity-id, claim-id}` 的跨檔形式。
- `position` 與 `structure` 各自要有 `claim-refs` 或 `gaps`。依據是官方文件時，主張的 evidence 用「固定文件」引用指向 `technical-documents.yaml`（D10）。
- `gaps` 沿用既有的 `{status, reason}` 格式。
- `equipment` 只允許出現在 `process` 與 `product` 節點。
- `ref` 可指向任何既有 entity，用於連結與反向連結。成品節點隱含指向本產品，不另外寫 `ref`。

**沒選的作法：**

- 獨立的 `spec-diagrams.yaml`：要另加進 `research_git.py` 的 `YAML_FILES` 與編譯流程，主張也必須用跨檔引用。
- 資料庫資料表：需要 migration。也和 Boris「交期是隨研究發布的主張」的決定不合。

### D2：驗證放在 `research_schema.py` 的新方法 `spec_diagrams()`

仿照 `flows()` 的寫法：在 `flows()` 之後由 `validate_research()` 呼叫，錯誤訊息沿用 `research-v1: ` 前綴，重用既有的 `text`、`array`、`day`、`ref` 等小工具。檢查項目對應 spec 各條：

- **適用範圍**：只有 `product` 可以宣告。`as-of` 必須是加引號的日期。
- **位置**：`enters-at` 在 `chain` 範圍內，`ref` 可解析。
- **結構圖**：`structure.assets` 每個都在 manifest 內，且依 `-desktop`／`-mobile` 成對；`structure.depicts` 為非空文字。
- **依據**：`position` 與 `structure` 各自的 `claim-refs`、`gaps` 至少有一項，`claim-refs` 必須存在於同檔 `claims`。
- **stage 與節點**：
  - stage id 唯一，節點 id 唯一。
  - `feeds` 指向的 stage 序號不小於來源節點的 stage。
  - Kahn 拓樸排序確認無環；恰好一個 `kind: product`，且位於最後一個 stage。
  - 從成品反向走訪，確認每個節點都到得了成品。
- **供應商**：
  - `company` 與 `name` 二擇一。
  - `listing` 套用既有代號正則，另外加上 CN（`^\d{6}\.(SZ|SS)$`）與 AT（`^[A-Z]{2,5}\.VI$`），或為 null 表示未上市。
  - `home` 為地區列舉：TW、US、JP、KR、CN、HK、DE、NL、AT；需要新地區時在 README 擴充。
  - `listed-as` 選填，非空文字。
  - **代號屬於地圖公司時拒絕**：比對 `companies/` 的所有 listing ticker 與 `legacy-keys`。
- **來源與缺口**：有供應商的節點或設備，`claim-refs` 與 `gaps` 至少要有一項；`claim-refs` 必須存在於同檔 `claims`。
- **供應狀態**：
  - `level`、`basis` 必須是列舉值；`claim-refs` 至少一筆。
  - 被引用主張的 `reviewed` 不得晚於 `as-of`。
  - `lead-time` 必須有 `normal` 與 `current`，單位同為 week 或 month，數字為正，`low ≤ high`。
  - `booked-until` 必須有 `YYYY` 或 `YYYY-MM`。
  - `allocation` 不得帶交期數字。
- **市場列舉的範圍**：新的 CN／AT 規則只用於 `spec-diagram`。公司檔 `listings` 的 `MARKETS` 列舉**不變**。

### D3：倍數由後端計算，只在一個地方算

`spec_diagram_payload()` 放在新模組 `backend/app/research_spec_diagrams.py`，由 `research_v2.detail_payload()` 呼叫。倍數的計算方式：

- 下限 = `current.low / normal.high`；上限 = `current.high / normal.low`。
- 沒有 `high` 時以 `low` 代替；`or-more` 時上限也以 `current.low` 計算。
- 使用 `Decimal` 的 ROUND_HALF_UP 取到小數一位，去掉尾端 `.0`。
- 回傳 `{low, high, display}`，例如 `≈3.8 倍`、`≈1.2–1.5 倍`、`≈3–4 倍`。

**沒選的作法：**

- 讓 Boris 手填倍數：會和交期數字脫鉤，而且驗算規則一樣要寫。
- 在前端計算：公開快照與 API 消費端拿到的值就可能和前端不一致。

紅黃燈仍由 Boris 寫入，系統不從倍數推導顏色。

### D4：S 編號與主張的取得

- **編號**：resolver 依以下順序走訪，依首次出現的順序編為 S1…Sn：
  1. `position.claim-refs`；
  2. `structure.claim-refs`；
  3. 製程樹：stage 順序 → 節點順序 → 節點本身的 `claim-refs` → `status.claim-refs` → 各設備的對應欄位。

  位置、結構、每個節點與設備都回傳自己的 S 編號陣列。
- **來源清單**：每項包含 claim id、statement、confidence、evidence（來源名稱、URL、locator、applicable-period）。evidence 為固定文件時，另外帶出 manifest 的 `doc-kind`、`publisher`、版本 `label` 與 `published`，讓讀者看得出依據是官方路線圖、廠商說明或正式規範。
- **主張的讀取**：resolver **直接依 claim id 讀取這些主張**，不依賴 `claims_payload()`，因為它有筆數上限，被截斷時 S 清單會不完整。
- **前端**：S 編號連到頁內 `#spec-source-S1`，來源清單項目再連到頁面上的對應主張與原文。

### D5：供應商解析與台廠判定

- **公司引用**：在同一 release 解析為 `{id, name, listings, taiwan}`。
- **台廠判定**：
  - 公司引用：有市場為 TW 的 listing（含 `.TW`／`.TWO`）即為台廠。
  - 文字供應商：依 `home: TW` 判定，所以長春集團這類台灣未上市公司也呈現為台廠。
- **代號顯示**：台股只顯示數字代號；其他市場加簡稱，例如「3110 日」「MKSI 美」「301200 中」。`listing: null` 顯示「未上市」，有 `listed-as` 時在代號旁註明母公司。
- **搜尋**：文字供應商不寫入任何 entity、alias 或搜尋索引。這個保證來自「不新增 entity」本身，另以測試確認搜尋結果沒有它們。

### D6：反向連結即時查詢，不建表

產品與公司的 detail 新增 `spec_diagram_refs`：

- 在同一 release 查 `kind='product' AND data ? 'spec-diagram'` 的快照，在 Python 掃描節點的 `ref` 與公司引用。
- 回傳 `[{product_id, product_name, node_id, node_label}]`。

目前只有 5 份圖解，查詢量很小。圖解超過約 50 份、或演練環境量到 detail 明顯變慢時，再改成投影表；那會是需要 migration 的另一個 change。

### D7：產品頁版型與製程樹的畫法

新元件 `frontend/components/ProductSpecDiagram.tsx`，放在 `ResearchExplorer` 產品頁既有內容之後、關係圖之前。三段的 id 分別為 `position`、`structure`、`process`，作為深連結，開啟時捲到該段。實作時須先確認 `/next` 目前沒有其他用途占用 hash。

- **位置圖**：沿用 `ResearchChain.tsx` 的步驟樣式橫向排列。並列項目在同一欄上下疊放。接入點在 `enters-at` 那一步下方畫出本產品方塊與 `entry-note`，並附「材料與設備 → 製程段」連結。手機改為直式清單。
- **結構圖**：沿用 `ResearchIllustrations` 的成對 `<picture>` 與失敗文字，圖上方標示 `depicts`（所示世代或平台）。
- **依據列**：位置圖與結構圖下方各有一行依據。
  - 有主張時：列出 S 編號、發布者與文件性質，例如「依據：S1 TSMC・廠商說明（2025-xx）」；文件性質為 roadmap 時加註「規劃」。
  - 只有缺口時：顯示「研究示意」，並附缺口說明（查過哪些官方來源）。
- **製程樹**：
  - 每個 stage 一欄（CSS grid），節點是可聚焦的卡片，內容為供應商 chip、狀態徽章、S 編號與設備清單。
  - 連線是一層絕對定位的 SVG：以 `ResizeObserver` 量卡片位置，從來源右緣中點到目標左緣中點畫三次貝茲曲線。直接進成品的線用銅色。
  - 聚焦或滑過節點時高亮相連的線與節點。
  - 每張卡片都有「供給 → X」文字：桌機以螢幕閱讀器文字提供，手機直接顯示。
- **寬度斷點**：
  - 寬度 ≥1100px：五欄並排。
  - 801–1099px：樹放在自己的 `overflow-x: auto` 容器內，頁面本身不溢出。
  - ≤800px：關掉 SVG 層，改為依 stage 分段的清單。
- **不用 Cytoscape**：節點內容是豐富的 HTML（chip、徽章、連結），canvas 節點做不到，也無法用 Tab 走訪。
- **過時提示**：在 client effect 中比較 `as-of` 與讀者當下日期，避免 SSR／hydration 不一致；static 版同樣適用。
- **公司頁**：只顯示 `spec_diagram_refs` 清單，不嵌入製程樹，符合「公司頁獨立」。

### D8：結構圖是手繪 SVG，不由資料產生

剖面的凸塊與錫球、分層爆炸圖，都需要人工構圖；用資料產生的堆疊方塊會失去這兩張圖的價值。

- 每張 SVG 都要有 desktop／mobile 兩版，登錄在 `research-assets.yaml`。
- 編譯時只複製被引用的資產。`research_compile.py` 原本只認 `diagram-assets`，現在也把 `spec-diagram.structure.assets` 算成引用（2026-11-05 實作時發現）。既有內容沒有規格圖解，投影結果不變。
- 有官方產品圖或結構說明時，用語與層次依官方繪製（D10）；週報附圖只作為版面參考。
- 圖中的標示應與製程樹節點名稱一致，例如「核心板」「增層」。
- 須遵守既有 SVG 安全規則：不能用 `<style>`，只能用 presentation 屬性。文字以系統中文字型呈現，接受各平台字型略有差異。
- 數量：ABF 兩張（剖面＋分層），HBM、伺服器 PCB、光模組、冷板各一張。

### D9：內容撰寫規則

- **主張的寫法**：
  - 交期主張寫成「誰、在何時、說了什麼」。例如「2026 年 10 月媒體引述供應鏈稱日東紡 T 玻纖布交期由 8 週拉長到 30 週以上」，`applicable-period` 寫該報導的期間。
  - 估計值寫明估計者，例如「高盛估 2027 年缺口 34%」，不寫成事實。
  - confidence 依證據性質決定：公司官方說法可以是 well-supported；媒體引述匿名供應鏈多為 inference。紅黃燈與 confidence 分開判斷。
- **來源**：
  - 依 README「新增或更新來源的流程」登錄 `sources.yaml`，只收免費來源。
  - 付費原文（例如券商報告）不登錄，改找免費的轉述報導；找不到就把該數字列為缺口。
- **伺服器 PCB**：CCL 節點以 `ref: product-high-speed-ccl` 連到高速 CCL 產品頁，高速 CCL 產品頁不另建一棵樹。
- **共用材料**：玻纖布等同時出現在 ABF 與 PCB 兩棵樹的材料，各自寫各自的供應商與來源；交期主張可以引用相同來源。
- **ABF 試做檢查點**：ABF 先完成，在演練環境由 Boris 對照附圖驗收版型與內容。通過後才寫其餘四個產品。驗收後若版型需要改，只需改一次。

### D10：官方產品圖與 roadmap 為準（Boris 2026-11-05）

**來源優先順序**：

1. 產品定義者的官方文件：產品圖、結構說明、技術白皮書、roadmap、法說會簡報。例如 CoWoS 看 TSMC，GPU 平台看 NVIDIA，HBM 看 SK hynix／Samsung／Micron。
2. 標準組織的正式規範，例如 JEDEC、OCP。
3. 供應商自己的官方產品頁。
4. 媒體與第三方，包括週報引用的報導。

**哪些內容要依官方**：

- 位置圖的步驟名稱與順序、結構圖的層次名稱與順序、`depicts` 的世代或平台，都依最高順位的可得來源。
- 第三方與官方不一致時：
  - 圖依官方繪製；
  - 第三方說法若仍有閱讀價值，以 `stance: counter` 的 evidence 或缺口保留在主張裡，不畫進圖；
  - apply 時把差異列給 Boris 確認。
- 交期多半沒有官方數字，仍用媒體與公司公告。若公司在法說會或公告中提到交期或產能吃緊，以公司說法為準。

**官方文件怎麼引用**：

- 登錄在 `technical-documents.yaml`：`doc-kind` 用 `roadmap`／`vendor-explanation`／`formal-specification`，版本固定 `published` 與 `locators`；入口網站登錄在 `sources.yaml`。
- 主張以「固定文件」形式引用，所以官方改版不會默默改掉舊引用。這沿用既有規則：文件更新不自動改寫研究，也不提升確定性。

**roadmap 的界線**：roadmap 只證明廠商的規劃，不證明出貨或客戶採用（既有 industry-map spec「主張與來源界線可追溯」）。所以：

- 引用 roadmap 的主張，confidence 對「廠商公布了這個規劃」可為 well-supported，但 statement 必須寫成規劃。
- 圖上標示「規劃」。

**官方圖片的使用權**：

- 官方產品圖通常沒有授權給我們轉載，依 `research-assets.yaml` 的規則不能登錄。
- 頁面上的 SVG 一律原創重繪，用語與層次和官方一致，再以來源清單連到官方原文。
- 只有官方明示可再利用的圖片，才登錄為資產並寫明 license 與 attribution。

**驗證器能做與不能做的**：

- 能做：檢查位置與結構「有依據或有缺口」，以及固定文件引用可以解析。
- 不能做：判斷某份文件是否真的是官方、是否為最新版。這仍要靠維護者查核；apply 的 task 會要求先查官方來源，並在完成註記列出查過的清單。

## Risks / Trade-offs

- **[官方 roadmap 改版後，圖解仍依舊版]** → 引用固定到文件版本，圖上顯示文件日期，讀者看得出依據的時點。改版時由維護者更新主張與圖解，再重新發布；若該文件已設定技術文件監測，會產生待核對候選。
- **[交期數字會過時，公開版仍會看到舊值]** → 每張圖都標示資料截至日，超過 60 天就提示可能已變動。更新交期只需改主張與 `as-of` 後重新發布研究版本與公開快照，不需要部署程式。
- **[文字供應商不能搜尋或遍歷]**：例如讀者搜尋日東紡會找不到。這是 Boris 選擇的取捨。→ 公司引用的供應商仍可點、可反查。之後若要把某家文字供應商升級為正式公司，改成公司引用即可，驗證器會拒絕兩種寫法並存。
- **[同一材料在多棵樹各自維護，可能不一致]** → 驗證器不檢查跨樹一致性。tasks 的走讀步驟會人工比對 ABF 與 PCB 共用節點的供應商。若之後圖解增加到不易人工比對，再另開 change 做共用節點庫。
- **[製程樹節點多，桌機中寬度擠]** → 801–1099px 時樹在自己的捲動容器內。offline e2e 以 1024px 與 390px 檢查頁面不溢出。
- **[連線依 DOM 量測，字型或延遲載入會讓線錯位]** → 監聽字型載入完成（`document.fonts.ready`）與 `ResizeObserver` 後重算。e2e 檢查每條連線的端點落在對應卡片邊緣附近。
- **[S 清單與主張區重複呈現]** → S 清單只放來源的精簡資訊，完整主張仍在既有的主張區；兩者互相連結。
- **[CN／AT 只對文字供應商開放，日後要把這些公司建成正式公司時仍需擴充 `MARKETS`]** → 這是刻意的範圍限制，記錄在 README。

## Migration Plan

1. 不涉及資料庫遷移。程式變更 merge 後，由 Boris 依 `docs/research-deployment.md` 從部署目錄部署。部署前的研究版本沒有 `spec-diagram`，閱讀照舊。
2. 研究內容依 `docs/research-drafts.md`／`research-publication.md` 以草稿匯入、驗證、發布成新的研究版本，含 SVG 資產上傳。
3. 公開快照由 Boris 在研究發布後手動建置與部署，部署前先徵得同意。
4. 回退：
   - 程式：依部署文件回退 image。舊程式的白名單沒有 `spec-diagram`，讀者只是看不到規格圖解，研究其他內容不受影響。
   - 研究內容：以 release restore 回到前一版。
   - 公開版：重新部署前一份快照。
