# ABF 規格圖解試做驗收

## 2026-11-12 第三版，待 Boris 試讀

Boris 在第二版回報操作複雜，聲明與依據干擾閱讀。他開啟的「防焊與表面處理」連結固定在第一版研究資料。本輪更新產品閱讀介面，兩個已發布版本都可直接查看。

- 舊版本直接顯示曝光機、表面處理線與各自的候選供應商。選「載入新版研究」會定位到第一個引用同一節點的工序「防焊開窗」，接續一項即可讀「焊墊表面處理」。[舊連結的防焊與表面處理](http://127.0.0.1:3016/next?focus=product-abf-substrate&release_id=58a8bee9-5087-58b8-b1de-946011f22567&panel=process&step=finish)
- 新版工序先列加工目的，再並排藥液、設備及各自的候選廠商。來源與待核對事項可就近展開。相同註記只列一次並保留適用對象。[新版焊墊表面處理](http://127.0.0.1:3016/next?focus=product-abf-substrate&release_id=4669a9a6-5d2b-578b-9afe-1c7a1a5474bd&panel=process&step=pad-finish)
- 工序可循序前後閱讀，也可開啟「全部工序」跳讀。材料設備超過三項時，以原研究順序顯示前三項，其餘可展開。手機上的全站導覽和搜尋由頁首按鈕開啟。

演練 image 為 `ac59cbea05c4`。以 320、390、1024、1440px 實測兩個 release，逐一切換新版 11 道工序、展開完整材料名單，確認畫面寬度、本機 HTTP 回應及瀏覽器例外。舊版手機第一屏可直接找到曝光機的候選商，切換研究版本後可讀到防焊開窗。前端 73 項 offline e2e、23 項 unit 及實際快照的 5 項工序與反向連結測試通過。演練部署 smoke 通過。

| 畫面 | 手機 | 桌機 |
|---|---|---|
| 原連結的防焊與表面處理 | [390px](abf-review-assets/abf-v3-390-finish.png) | [1024px](abf-review-assets/abf-v3-1024-finish.png) |
| 新版工序 | [390px 焊墊表面處理](abf-review-assets/abf-v3-390-pad-finish.png) | [1440px ABF 壓膜](abf-review-assets/abf-v3-1440-laminate.png) |

## 2026-11-07 第二版紀錄

[開啟 ABF 摘要](http://127.0.0.1:3016/next?focus=product-abf-substrate&release_id=4669a9a6-5d2b-578b-9afe-1c7a1a5474bd) · [預選 ABF 壓膜](http://127.0.0.1:3016/next?focus=product-abf-substrate&release_id=4669a9a6-5d2b-578b-9afe-1c7a1a5474bd&panel=process) · [直接開啟雷射開孔](http://127.0.0.1:3016/next?focus=product-abf-substrate&release_id=4669a9a6-5d2b-578b-9afe-1c7a1a5474bd&panel=process&step=laser-via)

1. 在摘要確認「晶片與記憶體整合封裝」的**封裝載板**步驟，展開結構圖與歷史交期。成品交期沿用 2026-09-14 的 TrendForce 001，當期 48–56 週、均衡 12 週。
2. 進入製程詳頁，由壓膜切到雷射開孔，展開供應商與依據，再返回同版本摘要。
3. 請確認剖面採 CoWoS-S 型式示意、分層圖的層數與厚度為示意，以及成品交期與長廣設備排程的紅色判讀。[原圖與官方差異清單](abf-spec-source-audit.md)

| 寬度 | 摘要 | 預選壓膜 | 雷射開孔 | 展開依據 |
|---|---|---|---|---|
| 320px | [摘要](abf-review-assets/abf-v2-320-summary.png) | [預選壓膜](abf-review-assets/abf-v2-320-laminate.png) | [雷射開孔](abf-review-assets/abf-v2-320-laser.png) | [展開 Ibiden 依據](abf-review-assets/abf-v2-320-evidence.png) |
| 390px | [摘要](abf-review-assets/abf-v2-390-summary.png) | [預選壓膜](abf-review-assets/abf-v2-390-laminate.png) | [雷射開孔](abf-review-assets/abf-v2-390-laser.png) | [展開 Ibiden 依據](abf-review-assets/abf-v2-390-evidence.png) |
| 1024px | [摘要](abf-review-assets/abf-v2-1024-summary.png) | [預選壓膜](abf-review-assets/abf-v2-1024-laminate.png) | [雷射開孔](abf-review-assets/abf-v2-1024-laser.png) | [展開 Ibiden 依據](abf-review-assets/abf-v2-1024-evidence.png) |
| 1440px | [摘要](abf-review-assets/abf-v2-1440-summary.png) | [預選壓膜](abf-review-assets/abf-v2-1440-laminate.png) | [雷射開孔](abf-review-assets/abf-v2-1440-laser.png) | [展開 Ibiden 依據](abf-review-assets/abf-v2-1440-evidence.png) |

截圖取自同一演練 release 的研究內容區。擷取長區塊時暫時隱藏固定的跳頁輔助連結。四種寬度均走過十一道工序、單項展開及同版本返回，頁面寬度檢查、結構圖載入與瀏覽器錯誤檢查通過。

### 演練與快照

- 演練 image 提交 `08af3cd9eeda`，部署 smoke 六項通過。草稿 `7f14e672-bec0-43ea-bbf8-2ea5a472c51f` 修訂 2 經完整驗證與閱讀預覽後發布，release 為 `4669a9a6-5d2b-578b-9afe-1c7a1a5474bd`。
- full 地圖驗證與 validator 套件通過。前端 typecheck、23 個 unit tests、73 個 offline e2e 通過。獨立 PostgreSQL 的 reader-navigation 套件 34 項通過。
- 快照 fixture 完整 crawl 57 項通過。上述真實 release 匯出、建置、leak scan 及 ABF／公司反連結 crawl 5 項通過。四種寬度往返均為 0 個 API 請求、0 個 HTTP 錯誤。比對演練 API 與快照的規格圖解內容、工序、來源相符，圖資 URL 指向快照副本。
- 每步比對正式服務容器、image、資料庫清單及掛載 volume，指紋一致。部署與 PG 報告在本 worktree 的 `.work/research-drill/`，草稿、截圖量測與真實快照驗證輸出在 `.work/abf-compact/`。

## 2026-11-05 第一版紀錄

演練發布日 2026-11-05。Boris 於 2026-11-06 判定此版未通過：同頁資訊過多、位置圖與產業地圖定義衝突，候選聲明干擾製程閱讀。以下截圖保留為第一版比較基準。

後續採用製程獨立詳頁線框。ABF 摘要沿用應用的「封裝載板」步驟；詳頁以四階段、十一工序呈現，預選壓膜，一次就地展開一項。新版實機複驗記在 change 的 task 5.6。

[開啟演練版 ABF 圖解](http://127.0.0.1:3016/next?focus=product-abf-substrate&release_id=58a8bee9-5087-58b8-b1de-946011f22567#position)

## 本輪內容

- 位置、剖面、分層及五欄製程樹：18節點、21連線，保留原圖全部製程類別與設備候選。
- 成品交期依Boris選擇採TrendForce第001期：均衡12週、當期48–56週，實際API算出約4–4.7倍；明標2026-09-14歷史期別。
- TSMC／味之素／Ibiden／南電／景碩官方閱讀範圍與NVIDIA roadmap已登錄；新增提供的Vera Rubin NVL72、中文3DFabric、NVIDIA Networking亦登錄查核版本。SemiWiki只作公開文章發現入口。
- 未核對的供應商以候選與缺口呈現；沒有相符公開依據的玻纖、CCL、雷射鑽孔交期不填數字。每週自動抓取不在此change範圍。

## 請確認的差異

完整逐項依據見[來源與原圖核對](abf-spec-source-audit.md)。主要差異為：

1. 剖面限定CoWoS-S型式，不代表所有CoWoS或特定Rubin平台。
2. 增層數量、厚度及上下對稱為研究示意，非指定料號；核心不綁定單一供應商。
3. 結構SVG只呈現層次，交期與供應狀態放在有來源、期別的節點。
4. 核心→增層→防焊／表面處理按加工順序連接，再接成品。
5. 成品交期口徑已依Boris決定替換；成品與長廣設備的紅色沿用原圖，待本次閱讀驗收確認。

## 三種寬度截圖

| 寬度 | 位置 | 實體結構 | 製程與供應商 |
|---|---|---|---|
| 1440px | [位置](abf-review-assets/abf-1440-position.png) | [結構](abf-review-assets/abf-1440-structure.png) | [製程樹](abf-review-assets/abf-1440-process.png) |
| 1024px | [位置](abf-review-assets/abf-1024-position.png) | [結構](abf-review-assets/abf-1024-structure.png) | [製程樹](abf-review-assets/abf-1024-process.png) |
| 390px | [位置](abf-review-assets/abf-390-position.png) | [結構](abf-review-assets/abf-390-structure.png) | [製程清單](abf-review-assets/abf-390-process.png) |

[成品交期卡片](abf-review-assets/abf-1440-lead-time.png)。1024px製程樹可在框內橫向捲動；390px改依stage順序閱讀。截圖由實際演練頁擷取；拍攝長區塊時只隱藏固定的「跳到主要內容」輔助連結，避免瀏覽器長截圖將它畫入區塊，沒有改動研究內容。

## 驗證記錄

- 程式image：`faa0da07d0e286c4fa1ec5262a8b798b82684751`，branch `worktree-propose-add-product-spec-diagrams`。
- `validate_map.py` full通過，97筆來源；OpenSpec strict與diff whitespace檢查通過。
- `deploy-rehearsal` smoke通過，DB migration維持0017。草稿修訂2驗證、預覽、發布成功；發布job `69d4e4d3-ee22-4e5a-9a62-739ecbf4dcb8`。
- 1440／1024／390px：無頁面水平溢出、無JS例外、無本機HTTP失敗；兩張結構圖於桌機／手機皆成功載入。桌機21連線，手機0條SVG連線，改以文字顯示供給對象。
- 正式環境容器ID、image、啟動時間、restart數、mount來源／目標／選項與資料庫清單一致。初次比較只因Docker回傳mount陣列順序不同；按Destination排序後逐欄完全一致。未更動正式服務。
- 本輪只有研究內容、SVG與記錄變更，未重跑已通過的全套程式測試；完整整合、公開快照及其餘四產品仍依後續tasks進行。

原始部署、API及瀏覽器檢查輸出保留於本worktree的 `.work/research-drill/` 與 `.work/abf-references/`。待新版 ABF 通過 task 5.6 複驗，再開始第 6 組。
