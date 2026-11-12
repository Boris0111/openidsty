# Tasks

**實作環境**

- 在本 change 自己的 worktree 與 branch 實作，不切換主 checkout。

**測試怎麼跑**

- 驗證器：`python scripts/validate_map.py`（full）與 `python tests/run_validator_tests.py`。後者會一併執行 `tests/test_research_schema.py`。
- 需要 PostgreSQL 的後端測試：在臨時、獨立的 PostgreSQL 容器上，以本 branch 的程式碼執行。整合時再由演練的 `pg-check` 跑一次。
- 前端（在 `frontend/` 執行）：
  - typecheck、`npm run test:unit`、offline e2e（`playwright.offline.config.ts`）；
  - `build:static`（fixture）加上 static e2e。

**演練環境的規則**（依 AGENTS.md 與 `docs/research-deployment.md`「合併前演練」）

- 實機驗證一律從本 change 的 worktree，以 `scripts/research_drill.py` 進行。
- 開始前記錄正式服務的指紋（容器、image、資料庫清單、volume）；每一步完成後核對，必須全部不變。
- Docker Desktop 是手動啟動，沒在執行時請 Boris 打開；要重啟它之前，先徵得 Boris 同意。
- 主機記憶體少，一次只跑一個重的 PG 或建置工作。

2026-11-06 修訂：第 1–5 組已勾項保留原試做的實作與測試紀錄。新閱讀流程的工作另列 5.7–5.10，須先完成，再執行 5.6 複驗。

## 1. Schema 與驗證器

- [x] 1.1 （2026-11-05：README 新增「產品規格圖解（選填，僅產品）」與「記錄要看什麼」的例外段，AGENTS.md 同步一句；範例放在 `<!-- spec-diagram-example -->` 標記區塊，`test_spec_diagram_readme_example_is_valid` 直接讀它當合法基準並通過）在 `industry-map/README.md` 新增「產品規格圖解」一節（design D1、D2、D5）。
  - 內容：欄位表、完整 YAML 範例、stage 與連線規則、供應商的兩種寫法、CN／AT 只用於顯示的代號格式、`home` 列舉、供應狀態與倍數規則、`as-of` 規則。
  - 另寫入「位置與結構的依據」：`claim-refs` 或 `gaps` 二擇一、`structure.depicts`、官方來源優先順序、roadmap 標示為規劃、官方圖片不轉載改原創重繪（design D10）。
  - 修訂「記錄要看什麼而非現在是多少」一節：加上規格圖解供應狀態這個例外，並寫明 `kpis`／`signals` 不變。
  - `AGENTS.md`「慣例」中 kpis／signals 那一條同步補一句，指向 README。
  - 驗證：README 範例原樣複製成 1.2 的合法 fixture，可以通過驗證。
- [x] 1.2 （2026-11-05：`spec_diagrams()` 加上 `SpecDiagramCheck`；`tests/test_research_schema.py` 新增 9 個測試、40 個突變子案例全數通過；`run_validator_tests.py` 全部通過，`validate_map.py` full 與 `--skip-prose` 對現有地圖都通過。另檢查：stage 沒有節點、成品不在最後一個 stage、`feeds` 指向不存在的節點、成品帶 `ref`、未知欄位）在 `scripts/research_schema.py` 新增 `spec_diagrams()`，於 `flows()` 之後由 `validate_research()` 呼叫，逐項實作 design D2。
  - 驗證：在 `tests/test_research_schema.py` 新增合法 fixture 與突變案例，每一類錯誤都被攔下，且訊息指出檔案與欄位。突變案例包括：
    - 非產品宣告；
    - 連線指回較早的 stage、有環、兩個成品、孤立節點；
    - 資產不存在或不成對、`structure.depicts` 為空；
    - 位置或結構既沒有 `claim-refs` 也沒有 `gaps`；
    - `company` 與 `name` 並存；
    - 文字供應商的代號屬於地圖公司（含只出現在 `legacy-keys` 的情況）；
    - 代號格式錯誤（CN／AT 合法案例要通過）、未知 `home`；
    - 有供應商但沒有來源也沒有缺口、引用不存在的 claim；
    - 主張的查核日晚於 `as-of`、交期單位不同、`allocation` 帶交期數字、`booked-until` 格式錯誤；
    - 材料節點帶設備。

    完成後 `python tests/run_validator_tests.py` 全數通過，`python scripts/validate_map.py` 對現有地圖仍通過（目前沒有任何產品宣告 `spec-diagram`）。

## 2. 後端 payload

- [x] 2.1 （2026-11-05：放在新模組 `backend/app/research_spec_diagrams.py`，由 `detail_payload()` 回傳 `spec_diagram`。`research_compile.py` 另把 `spec-diagram.structure.assets` 算成被引用的資產，否則結構圖不會進 release（design D8 已補記）。新測試檔 `backend/tests/test_research_spec_diagrams.py`：離線 3 項（附圖三種倍數、四捨五入、代號顯示），PostgreSQL 5 項，已加入 `research_pg_checks.py` 的 `reader-navigation` 與 `all`。在臨時 PostgreSQL（獨立 internal 網路、1 GB 上限、以 `7ebb8f9` API image 唯讀掛載 worktree）全數通過）在 `backend/app/research_v2.py` 新增 `spec_diagram_payload()`，產品 detail 回傳 `spec_diagram`（design D3–D5）。內容包括：
  - 公司引用的解析：名稱、listings、台廠旗標；
  - 文字供應商的台廠旗標與代號顯示文字；
  - 倍數 `{low, high, display}`；
  - S 編號與來源清單：依 claim id 直接讀取，不受 `claims_payload()` 的筆數上限影響。編號順序為位置 → 結構 → 製程樹；固定文件 evidence 帶出 `doc-kind`、`publisher`、版本日期。

  驗證：`backend/tests/test_research_v2.py` 新增測試（沿用 `chain_release` 的寫法）並通過，涵蓋：
  - 附圖三種交期的倍數依序為 `≈3.8 倍`、`≈1.2–1.5 倍`、`≈3–4 倍`；
  - `allocation`／`booked-until` 沒有倍數；
  - S 編號依首次出現的順序，位置與結構的依據排在製程樹之前；
  - 引用 `technical-documents.yaml` 的主張，來源清單帶出文件性質（例如 roadmap）與發布者；
  - 公司引用的名稱與 listing 解析正確；
  - 長春集團這類 `home: TW` 的未上市文字供應商被標為台廠；
  - 主張數量超過 `claims_payload()` 的上限時，S 清單仍然完整；
  - 沒有 `spec-diagram` 的產品不回傳這個欄位。
- [x] 2.2 （2026-11-05：`test_spec_diagram_reverse_links_stay_in_the_release` 通過：高速 CCL 與台廠公司各列出 ABF 的節點，別版研究的同名圖解只出現在別版，沒有規格圖解的產品回 `null` 與空清單）產品與公司的 detail 新增 `spec_diagram_refs`（design D6）。
  - 驗證：新增測試並通過：
    - 引用高速 CCL 的節點，會出現在高速 CCL 的 refs，並帶 `node_id`；
    - 欣興公司頁的 refs 包含 ABF 成品節點；
    - 別的 release 的圖解不會混入。
- [x] 2.3 （2026-11-05：搜尋三個文字供應商都沒有結果，有 alias 的地圖公司仍可搜到；含規格圖解的匯出 leak 檢查為空，結構圖 URL 改寫為快照副本且檔案存在。相關 8 個測試檔在臨時 PostgreSQL 上 122 passed；完整離線後端 `pytest tests` 286 passed、108 skipped（需 PostgreSQL 的案例）。測試用 Git 快照在容器內建立並把檔案權限改回 644，因為 Docker Desktop 掛載的檔案都帶執行位元）確認文字供應商不進入搜尋，公開快照可以匯出規格圖解。
  - 驗證：新增測試並通過：
    - 以文字供應商名稱呼叫 `/api/v2/search`，結果沒有公司候選；
    - `backend/tests/test_public_snapshot_export.py` 對含規格圖解的 fixture 匯出成功；
    - leak 檢查沒有發現禁用鍵，新欄位沒有與 `FORBIDDEN_KEYS` 重名。

## 3. 產品頁的規格圖解

- [x] 3.1 （2026-11-05：`/next` 原本只用 `#company-data` 與 `#rs-section-…`，沒有衝突。規格圖解放在研究內容之後、關係圖之前，以全頁寬呈現；主張加上 `#claim-<id>` 錨點，供來源清單連回。新 spec 的 2 個案例通過）實作 `frontend/components/ProductSpecDiagram.tsx` 的骨架、位置段與結構段，並把型別加到 `frontend/lib/research-api.ts`（design D7）。
  - 三段的 id 為 `position`、`structure`、`process`，可作為深連結；位置段的接入點附「材料與設備 → 製程段」連結；結構段沿用 `ResearchIllustrations`，上方標示 `depicts`。
  - 位置圖與結構圖下方各有依據列：有主張時顯示 S 編號、發布者與文件性質，roadmap 加註「規劃」；只有缺口時顯示「研究示意」與缺口說明。
  - 實作前先確認 `/next` 沒有其他用途占用 hash。
  - 驗證：新增 `frontend/tests/offline/research-spec-diagram.spec.ts`，以下案例通過：
    - 三段順序固定；
    - 以 `#process` 開啟時捲到製程段，頂端位置列與麵包屑仍在；
    - 結構圖失敗時顯示文字；
    - 依據為 roadmap 時，依據列顯示發布者、「路線圖」與「規劃」；只有缺口時顯示「研究示意」；
    - 沒有 `spec_diagram` 的產品頁和改動前一樣。
- [x] 3.2 （2026-11-05：通過。801–1099px 另加一行「可在框內左右捲動」提示，因為 1024px 截圖中成品欄落在框外，讀者不易發現）實作製程樹的桌機版：
  - 每個 stage 一欄，節點為可聚焦卡片，以 `ResizeObserver` 與 `document.fonts.ready` 量測後畫出 SVG 連線；
  - 聚焦或滑過節點時高亮相連的節點與連線；
  - 801–1099px 時，樹放在自己的橫向捲動容器內。

  驗證：offline e2e 新增案例並通過：
  - 1440px 時，每條連線的端點落在對應卡片邊緣附近；
  - Tab 到預浸材時，玻纖布與核心板被標為相連；
  - 1024px 與 1440px 都沒有頁面水平溢出（`expectNoHorizontalOverflow`）。
- [x] 3.3 （2026-11-05：通過。另確認母公司代號會註明「母公司 Element Solutions」；過時提示在讀者日期回到 60 天內時就消失）實作卡片內容與圖例：
  - 供應商 chip：台廠為銅色，無障礙名稱含「台廠」；代號顯示規則依 D5；
  - 紅黃徽章帶文字與倍數或依據；
  - 沒有狀態時顯示「無交期數字」；
  - 圖例、資料截至日，以及超過 60 天的提示（在 client effect 中計算）；
  - S 編號連到來源清單，來源清單再連到主張與原文；
  - 「供給 → X」文字：桌機為螢幕閱讀器文字，≤800px 直接顯示，並改為依 stage 分段的清單、關掉 SVG 層。

  驗證：offline e2e 新增案例並通過：
  - 390px 依 stage 順序閱讀、每個節點都寫明供給對象、頁面不溢出；
  - 以 `page.clock` 把日期設在 `as-of` 後 90 天，出現過時提示；
  - 徽章文字為「紅｜≈3.8 倍」與「紅｜配額」；
  - 台灣未上市供應商的無障礙名稱含「台廠」；
  - 點選 S1 跳到來源清單；
  - 文字供應商不是連結，公司引用可以開啟公司頁。
- [x] 3.4 （2026-11-05：通過）產品頁與公司頁顯示「出現在哪些規格圖解」，連結到 `/next?focus=<product>#process` 並定位到該節點。
  - 驗證：offline e2e 新增案例並通過：
    - 高速 CCL 產品頁列出伺服器 PCB 規格圖解，點選後開啟製程段，該節點取得焦點；
    - 公司頁只有這份清單，沒有嵌入製程樹。
- [x] 3.5 （2026-11-05：typecheck 通過、`npm run test:unit` 23 項通過、完整 offline e2e 70 passed，含新 spec 6 項。截圖目視檢查 1440、1024、390 三種寬度後，限制了結構圖的最大寬度）在 `docs/frontend.md` 補上規格圖解元件的說明：三段、斷點、連線量測、測試寫法。
  - 驗證：typecheck、`npm run test:unit`、完整 offline e2e 全數通過。

## 4. 公開快照

- [x] 4.1 （2026-11-05：fixture 的冷板加上規格圖解（結構圖沿用快照內唯一的資產檔），奇鋐加上反向連結。新增 `frontend/tests/static/spec-diagram.spec.ts`：1440px 與 390px 三段可讀、結構圖實際載入、徽章帶倍數、頁面不溢出，公司頁列出所在規格圖解。`build:static`（fixture，`--no-crawl`）成功且 leak scan 通過，`test:e2e:static` 55 passed，crawl 本身也走過冷板產品頁，沒有 `/api` 請求與 404）公開快照納入規格圖解：
  - `frontend/tests/static/fixture-snapshot.ts` 與 `scripts/write-fixture-snapshot.mjs` 加入一個含規格圖解、反向連結與範例 SVG 的產品；
  - `docs/public-snapshot.md` 的公開清單加入「產品規格圖解（含有日期的供應狀態）」，並說明它與題材指標數值的差別。

  驗證：`build:static`（fixture）成功，static e2e crawl 在桌機與手機 viewport 造訪該產品頁時：
  - 沒有 `/api` 請求、沒有快照 404；
  - 規格圖解三段可讀；
  - leak scan 通過。

## 5. ABF 載板試做

- [x] 5.1 （2026-11-05：Boris 手邊沒有週報，改為 apply 時從機構的公開資料起查，見 5.2。來源的決定記在 proposal 的決定表）~~向 Boris 取得 11/1 週報的 S1–S16 來源清單~~，改為確認來源的起點：週報不可得，以機構法人與研究機構的公開資料為起點。
- [x] 5.2 （2026-11-05：原圖已補齊；逐項交期、倍數、市占、產能年與缺口估計處置見 `docs/abf-spec-source-audit.md`。本輪新增4個媒體來源與味之素官方建廠計畫，full驗證通過，共92筆來源。未取得精確配對的數字列缺口，不填圖。Boris已選擇成品採TrendForce第001期48–56週／均衡12週，明標2026-09-14歷史期別）依 README「新增或更新來源的流程」，為附圖一的每個數字找免費可讀的來源：
  - 舊缺口紀錄已由本輪原圖逐項核對取代；001公開全文與008僅摘要分開記錄，明細見查核底稿。每週自動追蹤不在本change範圍。
  - **起點**：TrendForce 新聞稿、SemiAnalysis 免費文章，以及引述 JPM、Goldman Sachs、BofA、Morgan Stanley 等券商報告的免費媒體報導。
  - **券商報告原文不登錄**：只發給客戶、讀不到，也有轉載授權風險。改登錄引述它的媒體報導，主張寫成「某媒體引述某機構估計」。
  - **公司官方說法優先**（design D10）：法說會、IR 新聞稿、年報與月營收說明。與機構說法不一致時以官方為準。
  - **登錄方式**：免費可讀者登錄 `industry-map/sources.yaml`，`verified`／`unverified` 照實標示；找不到可讀來源的數字列為缺口，不寫進圖。

  驗證：`python scripts/validate_map.py` 通過；完成註記逐項列出附圖一的數字（交期、倍數、市占、產能年份、缺口估計）的處置：登錄的 source id、依據的官方或機構文件，或列為缺口。
- [ ] 5.3 查 ABF 相關的官方產品圖、結構說明與 roadmap（design D10），至少包括：
  - 2026-11-05：官方來源與閱讀範圍已核對，登錄TSMC、NVIDIA GTC2025 roadmap、味之素、Ibiden、南電、景碩及Boris補充的三個官方入口。欣興、完整CoW／oS文件與原廠圖片無法取得部分明列缺口；不把第三方圖畫成官方已驗證。差異清單見 `docs/abf-spec-source-audit.md`，待5.6 Boris確認，因此本項保留未勾選。
  - TSMC 的 CoWoS 製程說明（CoW／oS 步驟）；
  - NVIDIA 的平台 roadmap；
  - ABF 膜原廠（味之素）的增層結構說明；
  - 載板廠（Ibiden、欣興、南電、景碩）的官方產品頁。

  可用者登錄 `technical-documents.yaml`（含版本、發布日與 locator）與 `sources.yaml`。

  驗證：
  - `python scripts/validate_map.py` 通過；
  - 完成註記列出查過的官方來源與結果（已登錄、未公開或無法取得）；
  - 列出附圖二、附圖三與官方說法的差異（用語、層次、順序），交 Boris 確認後以官方為準。
- [x] 5.4 （2026-11-05：ABF五stage、18節點、21條連線與原圖設備／供應商候選已寫入；已核對主張帶期別，未核對候選明列缺口。位置／結構引用固定官方文件。full驗證通過；演練實際API與1440／1024／390px畫面確認成品為≈4–4.7倍，採Boris選定的2026-09-14 TrendForce口徑。無來源數字未填圖，紅色維持原圖判讀待5.6驗收）在 `industry-map/products/product-abf-substrate.md` 寫入以下內容（design D9、D10）：
  - 主張：供應商名單與交期／供應狀態，每筆寫明誰、何時、說了什麼，以及 `applicable-period`；
  - 依附圖一寫出 `spec-diagram` 的製程樹：五個 stage、全部節點與設備、供應商；已在地圖的公司用公司引用，其餘用文字；
  - 位置：依 5.3 的官方說明寫出（附圖二上半只作版面參考），並以 `claim-refs` 引用官方文件；
  - `structure.depicts` 與依據：依 5.3 的結果填寫；
  - 紅黃燈依附圖寫入，Boris 再確認；`as-of` 填實際資料截至日；
  - 更新散文的「供應角色與公司」與 `gaps`。

  驗證：
  - `python scripts/validate_map.py` full 通過；
  - 後端算出的倍數與附圖一致；若不一致，是附圖還是數字範圍有誤，交給 Boris 決定；
  - 沒有來源的數字沒有寫進圖裡；與官方不一致的第三方說法沒有畫進圖裡。
- [x] 5.5 （2026-11-05：剖面與分層各desktop／mobile兩版原創SVG完成；full驗證的hash與安全檢查通過，已目視檢查390px與1100px，未轉載官方或週報圖片。剖面限定CoWoS-S型式、層數非實際設計，官方閱讀限制保留於產品）手繪 ABF 的兩張結構 SVG：剖面（附圖二下半）與分層（附圖三），各有 desktop／mobile 兩版，登錄到 `research-assets.yaml`。用語與層次依 5.3 的官方說明，附圖只作版面參考；官方圖片不轉載。
  - 驗證：`validate_map.py` 的資產檢查（hash、SVG 安全規則）通過；圖中標示與製程樹節點名稱及官方用語一致；390px 下文字可讀。
- [ ] 5.6 **檢查點：Boris 驗收 ABF 試做。** 在演練環境部署本 branch（`deploy-rehearsal --commit <HEAD>`），依 `docs/research-drafts.md` 以草稿匯入並發布研究內容，然後截 1440px、1024px、390px 三種寬度的圖，連同 5.3 的官方差異清單，交給 Boris 對照附圖閱讀驗收。
  - 2026-11-05：已部署程式提交 `faa0da07d0e2`，smoke通過；草稿 `b6e2522a-c902-436b-912a-43e190f7c5ed` 修訂2驗證、預覽、發布成功，演練release為 `58a8bee9-5087-58b8-b1de-946011f22567`。三種寬度均無頁面水平溢出、JS錯誤或本機失敗請求，圖資載入成功；正式容器、image、資料庫清單與volume指紋不變。截圖與差異檢視入口見 `docs/abf-pilot-review.md`；當日交付 Boris 驗收。
  - 2026-11-06：Boris 驗收未通過。產品頁過密、位置圖與產業地圖定義衝突、重複聲明干擾閱讀。已採用緊湊製程獨立詳頁線框；新版演練複驗仍待完成。
  - 2026-11-07：第二版已交複驗，演練 release、四種寬度截圖與原圖差異入口見 [ABF 試做驗收](../../../docs/abf-pilot-review.md)。5.3 的來源差異與 5.6 的閱讀及紅色判讀待 Boris 確認。
  - 2026-11-12：Boris 回報頁面與操作過於複雜，免責和依據干擾主文。依回饋調整摘要及製程詳頁，並涵蓋指定舊版節點連結。演練 image `ac59cbea05c4` 已部署，兩版研究、四種寬度與跨版本定位實測通過。第三版待 Boris 試讀。[畫面與驗證紀錄](../../../docs/abf-pilot-review.md)
  - 驗證：Boris 的驗收結論與日期記在完成註記。要改的版型或內容先修正並重新驗收；通過後才開始第 6 組。
  - 正式服務指紋不變。

### ABF 複驗前的重做項目

- [x] 5.7 定義產品專屬的階段、工序與節點／設備引用；補 README、驗證與 detail 投影。以合法內容、重複 ID、失效引用與舊 release 的 fallback 驗證。 （2026-11-07：README 合法範例、ID／引用突變測試及 detail 工序投影／舊版清單測試通過。）
- [x] 5.8 重做產品摘要、獨立詳頁與跨頁連結。offline e2e 檢查唯一的應用位置、可收合的結構／歷史交期、就地展開工序與供應商依據、同版本返回、舊入口與鍵盤操作。 （2026-11-07：9 個工序 offline e2e 通過，涵蓋 320／390／1024／1440px、鍵盤切換、瀏覽器返回、舊版本與圖片載入失敗。）
- [x] 5.9 依採用線框將 ABF 編為四階段十一工序。核對 IC Components 通用流程、味之素與 Ibiden 原文及既有供應商證據，確認證據適用的工序；執行 full 地圖驗證並檢查已記錄的材料、設備、候選與來源皆可追查。 （2026-11-07：full 通過。4 階段／11 工序可追溯全部 18 節點、13 設備與 14 筆主張，來源範圍見 docs/abf-spec-source-audit.md。）
- [x] 5.10 更新公開快照與實機演練。static crawl 檢查工序深連結與返回，不出現 API 請求或 404；演練發布新版 ABF，截取摘要、預選壓膜、改選開孔及來源展開畫面。檢查 320／390／1024／1440px 的緊湊排版與正式服務指紋，把新 release 交 5.6 複驗。 （2026-11-07：演練發布 4669a9a6-5d2b-578b-9afe-1c7a1a5474bd。四寬度實機走讀、16 張截圖、真實版本 static 工序與反連結測試 5 項及 leak scan 通過，詳見 docs/abf-pilot-review.md。）

## 6. 其餘四個產品

每個產品都依 design D9、D10 完成以下工作：

- **先查產品定義者與標準組織的官方產品圖、結構說明與 roadmap**，可用者登錄 `technical-documents.yaml`，完成註記列出查過的來源與結果。候選例如：
  - HBM：SK hynix、Samsung、Micron 與 JEDEC；
  - 伺服器 PCB：NVIDIA 平台說明；
  - 光模組：NVIDIA、Broadcom 與相關標準組織；
  - 冷板：NVIDIA 與 OCP。
- 查免費來源並登錄 `sources.yaml`；
- 寫主張與 `spec-diagram`，含位置、stage、節點與設備、供應商。位置與結構依官方為準；沒有官方資料時以缺口寫明查過的來源；
- 只對查得到交期的節點填供應狀態，缺資料者省略交期列，具體缺口可按需查閱；
- 手繪一張結構 SVG（desktop／mobile）並登錄資產；
- 更新散文與 `gaps`。

紅黃燈由 Boris 確認後才寫入。查不到可公開閱讀來源的供應商不列入，改寫成缺口。

- [ ] 6.1 HBM 堆疊（`product-hbm-stack.md`）。
  - 驗證：`validate_map.py` full 通過；演練預覽中，摘要與獨立詳頁可往返，適用工序可展開，1440px 與 390px 皆無溢出。
- [ ] 6.2 伺服器 PCB（`product-server-multilayer-pcb.md`）：CCL 節點以 `ref: product-high-speed-ccl` 連到高速 CCL 產品頁。
  - 驗證：`validate_map.py` full 通過；與 ABF 共用的節點（玻纖布、銅箔、鑽針、曝光等）逐一人工比對供應商與來源，差異寫在完成註記並說明原因；高速 CCL 產品頁出現反向連結。
- [ ] 6.3 光模組（`product-optical-transceiver.md`）。
  - 驗證：同 6.1。
- [ ] 6.4 冷板（`product-cold-plate.md`）。
  - 驗證：同 6.1；冷板頁頂端仍是 AI 機櫃液冷的步驟位置列（industry-explorer 修改後的情境）。

## 7. 整合驗收（演練環境）

- [ ] 7.1 以本 branch 的 HEAD 完整演練：
  - `down` → `restore --backup latest` → `deploy-rehearsal` → `rollback-rehearsal` → `pg-check --suite all` → `rebuild-check`；
  - 以草稿匯入並發布五個產品的研究內容，走讀五個產品頁與兩個反向連結頁。

  驗證：
  - 演練報告都在 `.work/research-drill/`；smoke 全過；`rebuild-check` 兩邊一致；
  - 五頁在 1440px、1024px、390px 都可讀且無溢出；
  - 正式服務指紋每一步都不變。
- [ ] 7.2 以演練發布的研究版本建置公開快照（不部署），執行 static crawl 與 leak scan。
  - 驗證：crawl 造訪五個產品頁，沒有 `/api` 請求與 404；規格圖解的內容與演練私人服務相同；leak scan 通過。
- [ ] 7.3 Boris 依跨頁旅程做閱讀驗收：產業地圖 → 供應鏈 → 產品規格圖解 → 公司頁，以及反向連結回到製程樹。
  - 驗證：驗收結論與日期記在 `docs/research-acceptance.md`；需要修正的項目修完並重新驗收。

## Workflow follow-up

- tasks 全部完成後，在 branch 上 archive，再把 PR 交給 Boris merge。
- merge 後由 Boris 依 `docs/research-deployment.md` 從部署目錄部署，再以草稿流程發布研究版本；部署紀錄的 smoke 結果寫入 `docs/research-acceptance.md`。
- 公開快照的建置與部署由 Boris 手動執行，部署前先徵得同意（industryflow.pages.dev）。
