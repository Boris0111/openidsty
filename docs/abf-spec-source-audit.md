# ABF 規格圖解來源與原圖核對

查核日期：2026-11-05。對應 `add-product-spec-diagrams` tasks 5.2–5.5。
本文件是研究工作底稿，不是已發布的研究或供應商交易清單。

## 參考圖身分

本次 Boris 補提供三張圖片，附件目錄 ID `8B6FD710-FA44-481B-962C-70C26844C2F1`：

- Photo 1：五欄製程樹，圖內資料截至 2026-10-25，來源標為 S1–S16，但未附對應原文清單。
- Photo 2：11/1 週報的 ABF 分層爆炸圖。
- Photo 3：供應鏈位置與 CoWoS 剖面。

注意：tasks 5.5 的「附圖二下半／附圖三」編號和此次附件順序不同；交付以「剖面＋分層」兩種圖意為準。圖片僅作版面與待查清單，不登錄為可公開轉載資產。

## Photo 1 數字逐項處置

「缺口」表示本輪未取得支持該精確數字及適用範圍的可讀證據，不表示已證明原圖錯誤。下表的 source id 對應 `sources.yaml`。不同來源的市場基準、期別及產品範圍不能混算。

| 原圖項目 | 本輪證據與處置 |
|---|---|
| 全圖資料截至 2026-10-25 | 僅為原圖日期；新的查核日不能讓舊期別自動更新。每筆主張另列資料期間。 |
| T 玻纖紗／布：8 週→30 週以上，約 3.8 倍（S1、S2） | 未取得對應的正常／目前交期配對；保留缺口，不寫徽章。30/8 四捨五入為 3.8 只是算式正確，不是交期證據。 |
| 日東紡約九成市占（S1、S2） | `trendforce-nittobo-20260204` 引述 Nikkei 的全球 T-glass 市場估計；只能寫「TrendForce 引述」，不能擴大為所有玻纖紗／布，亦非公司官方市占。 |
| 日東紡新產能最快 2027 年中（S1、S2） | 同篇報導可讀到福島新設施 2027 年投入的說法，但不足以證明「年中」、各地合格出貨時點；精確月份仍缺口。另有不同年度／不同製程的擴產報導，不混成同一工廠。 |
| 預浸材與核心板 CCL：正常8–10週→非長約12週以上，約1.2–1.5倍（S8） | 未取得同口徑數字；原圖自身已註明數字指 CCL、載板專用核心材料未單獨數字。因此不可將 CCL 交期直接賦予預浸材或載板核心，兩者保留缺口。 |
| ABF 膜：限量供應、優先 AI（S4、S5） | 未取得公司官方的適用客群與配額規則；本輪不填 allocation 狀態。不能從載板成品交期推導原料配額。 |
| ABF 膜漲價至少30%（S4、S5，Photo 2亦有） | 搜尋出現投資人要求漲價、供應鏈轉述等不同口徑，未取得一致的原廠通知與生效期；不把要求／預期寫成已實施，保留缺口。 |
| 味之素新廠2032年投產（S4、S5） | `ajinomoto-abf-new-plant-20260507` 官方公告支持2028年動工、2032年預定運轉；寫成計畫，不能寫成已投產。 |
| 東台接單看到2027年底（S13） | `tongtai-drilling-orders-20261020` 直接採訪董事長，描述PCB鑽孔設備訂單能見度；不能當所有機械鑽孔機的目前交期或所有供應商共用徽章。 |
| 尖點2028年月產9,000萬支（S14–S16） | `topoint-capacity-20260820` 轉述公司計畫，指2028年底鑽針月產能目標，不是目前產量，也不是交期。 |
| 長廣真空壓膜機排到2031年（S9、S10） | `cls-eternal-abf-20260917` 是財聯社報導高盛與管理層交流，非券商原文。可作 inference 主張，限定長廣中高階設備及2026年9月報導期間。 |
| 長廣中高階市占約95%（S9、S10） | 同篇支持該市場範圍，不能擴大成所有真空壓合設備市占；保留報導歸屬。 |
| 部分雷射鑽孔設備超過30個月（S11、S12） | 未取得可辨認設備、供應商與資料期別的原文；不套到整組設備，保留缺口。 |
| ABF成品：3–4個月→12個月，約3–4倍（S6、S7；Photo 2亦有） | 本輪可讀替代依據為 `trendforce-weekly-radar-public` 第001期（2026-09-14）：48–56週／均衡12週，為另一口徑；約4–4.7倍。Boris於2026-11-05選擇「採TrendForce公開原文數字，明標歷史期別」；已寫入試做。原圖精確配對未核實，不混用週／月。 |
| ABF成品2026-06已逾30週（S6、S7） | 尚未取得6月當期可讀原文；9月數字不能倒推6月，保留缺口。 |
| 高盛估2026H2缺口14%、2027年34%（S6、S7；Photo 2亦有） | `cls-eternal-abf-20260917` 可讀同組估計，寫「財聯社引述高盛估計」並列期間，不作已發生缺口或所有規格的短缺率。 |
| 紅／黃與資料編號 | 顏色是維護者判讀，不從市占或倍數自動推導；新來源編號由後端依出現順序產生，不能假裝已取得週報原S1–S16。 |

另行提供的 TrendForce 2026-11-02 表格：第008期公開頁目前只有摘要，全文要求免費訂閱。收到圖片與已核對公開原文分開記錄，不用第001期相同數字冒充第008期已驗證。

## 原圖節點與設備清單

保留完整待查清單，尚未逐家核對者不得標為已確認能力或具名交易：

- 上游原料：玻纖紗、樹脂原料、電解銅、矽填料。
- 材料：玻纖布、樹脂清漆、極薄銅箔、乾膜光阻、電鍍／化學銅藥液、ABF增層膜、防焊油墨／乾膜、表面處理藥液。
- 中間材：預浸材、核心板CCL；CCL下另列真空壓合機。
- 核心板製程：機械鑽孔機、鑽針、電鍍線、曝光機／LDI。
- 增層製程：真空壓膜機、雷射鑽孔機、除膠渣／鍍銅線、曝光機／LDI。
- 防焊與表面處理：曝光機、表面處理線。
- 成品：ABF載板；AOI與電測。

供應商文字與代號須在5.4逐項核對；圖上供應商不是已證明可互換，也不是任何載板廠的採購名單。設備不能掛在 `kind: material` 節點，CCL製造設備需要對應製程角色，不能直接照抄成違反Schema的欄位。

## 官方來源閱讀範圍（5.3）

| 官方來源 | 已讀範圍／限制 |
|---|---|
| [TSMC CoWoS](https://3dfabric.tsmc.com/english/dedicatedFoundry/technology/cowos.htm) | 已讀S／R／L公開文字，登錄 `tsmc-cowos-types`／`public-reading-20261105`。S為矽中介層；R為RDL；L為RDL加局部矽互連。圖片請求受限、CoW／oS完整步驟未取得，明列缺口；未由文字冒充逐圖核讀。 |
| [NVIDIA Rubin公告](https://nvidianews.nvidia.com/news/rubin-platform-ai-supercomputer) | 2026-01-05平台公告不證明ABF精確剖面。[GTC2025官方簡報](https://images.nvidia.com/nvimages/gtc/pdf/GTC2025_Highlights_v2.pdf)已下載55頁並目視核讀第26頁，登錄 `nvidia-gtc2025-platform-roadmap`／`gtc2025-highlights-v2`，`doc-kind: roadmap`。圖中Blackwell／Rubin／Feynman為2025年的規劃，不能當2026年出貨事實。原始PDF保存hash；bundled converter遇Windows暫存及缺OCR失敗，改用PDFium渲染目視閱讀，未宣稱全文轉換成功。 |
| [味之素材料說明](https://www.ajinomoto.com/innovation/our_innovation/buildupfilm) | 已登錄 `ajinomoto-abf-material-build-up`；支持層間絕緣材料與雷射加工、鍍銅，不支持固定層數。 |
| [Ibiden Flip Chip PKG](https://www.ibiden.com/product/electronics/merchandise/fliptippkg/) | 已登錄 `ibiden-flip-chip-process`；SAP與Micro-Via能力，非具名客戶驗證。 |
| [欣興](https://www.unimicron.com/) | web open 502；產品子頁亦無法讀取，記not-obtained，不宣稱未公開。 |
| [南電覆晶載板](https://www.nanyapcb.com.tw/nypcb/chinese/Product/ICIntroduction) | 已讀晶片與電路板間電性介面、扇出與solder bumps文字，登錄 `nanya-pcb-flip-chip-definition`；圖片層次未完成目視核對。注意南亞塑膠與南亞電路板為不同公司，不能拿前者產品／擴產證據替代。 |
| [景碩FCBGA](https://www.kinsus.com.tw/en/product/products/technologies/fcbga) | 官網可讀，登錄 `kinsus-fcbga-overview`；描述FCBGA與高階CPU／GPU應用，未見ABF文字，不能將泛稱FCBGA當完整ABF結構依據。 |
| [日東紡電子材料](https://www.nittobo.co.jp/eng/business/electronicmaterials/index.htm) | 官方區分低熱膨脹T-glass與低介電NE-glass；兩者不能以「高階玻纖」一詞混用。 |

## 原圖與官方範圍差異，交付前待確認

Boris補充來源（2026-11-05）亦已核讀並登錄：Vera Rubin NVL72產品頁支持系統層級的GPU／CPU／網路組件，未公開ABF層數或交期；TSMC中文3DFabric頁區分SoIC／CoWoS／InFO並明示圖表僅供示範；NVIDIA Networking區分scale-up與scale-out。三者以查核版本 `public-reading-20261105` 保存閱讀範圍，網頁發布日期未知維持null。NVIDIA datasheet連結已定位但未作本輪ABF圖的剖面依據。

[SemiWiki TSMC索引](https://semiwiki.com/category/semiconductor-manufacturers/tsmc/)登錄為公開媒體發現入口，並核讀[2026-10-26具體文章](https://semiwiki.com/semiconductor-manufacturers/tsmc/371610-inside-the-package-powering-modern-ai/)所連TSMC官方來源；留言需註冊，不納入查核。該索引不當作具體主張證據，不以第三方解讀補成官方完整製程文件。

1. Photo 3畫完整矽中介層，應明確命名「CoWoS-S型式示意」，不可泛稱所有CoWoS，更不能直接稱為Rubin剖面（S／R／L結構不同）。
2. Photo 2的固定層數、對稱N層及厚度是示意，不是特定平台BOM或設計規則；只支持畫出上／下增層、核心與連接層次。核心不應寫成全部產品必然採某一家T玻纖布。
3. 原圖將時效性價格、交期與預測寫進結構圖。重繪時結構SVG保留技術層次；可核對數字放在有日期、來源的製程節點／主張，避免改數字就要重繪剖面。
4. 原圖的三段製程都直接連成品，容易被讀成平行替代；須核對核心→增層→防焊／表面處理的順序，不能把材料流與工序順序混為同一因果。

上述官方差異仍待Boris在5.6檢查點確認。5.4產品草稿與5.5四張原創SVG已實作；完整CoW／oS文件與原廠圖片的閱讀限制均保留在產品缺口。只部署到演練環境供閱讀驗收，尚未發布到正式服務。

## 2026-11-07 工序與證據複核

- 通用階段依 IC Components「IC 載板製造流程」整理。四階段十一工序為研究閱讀順序（inference）；各廠實際層數、重複次數及驗收站點依料號調整。
- ABF 壓膜引用味之素的增層絕緣材料說明。雷射開孔、圖形與鍍銅另引用 Ibiden 的 Micro-Via／SAP 段落。孔壁前處理引用 MKS Atotech 的除膠渣及化學銅產品說明。
- 長廣的 2031 年設備排程只隨壓膜設備顯示。機械鑽孔設備的訂單能見度與鑽針產能計畫分別附在東台、尖點。原圖其餘候選仍保留待查範圍。
- 原圖把 AOI 與電測合列。依 KLA、由田、牧德公開產品說明，已將可追溯的光學檢測能力放在外觀檢查。電性測試單獨列設備與候選缺口。成品廠商可在最後一道工序查閱。
- 成品交期沿用 TrendForce 第 001 期，資料期別是 2026-09-14。新工序的查核日不更新歷史供應數據。

新增的公開資料、閱讀章節與查核界線均登錄於產品主張與固定文件版本 `reading-20261107`。
