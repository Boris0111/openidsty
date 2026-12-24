# 供應鏈圖鑑審閱清單

逐筆記錄每個產品詞條的列名公司、角色與來源。表格由地圖資料產生（`industry-map/products/*.md` 的 `listed-companies` 與 `industry-map/sources.yaml` 的 `notes`），內容與地圖一致。

判讀方式：

- 「列名」只表示公開資料顯示該公司提供這類產品，不代表客戶、量產階段、份額或逐料號的能力。
- 「來源支持的內容與限制」寫的是實際查閱的段落，沒有讀過的部分會標明。
- 查閱日沿用既有來源登錄的日期；本次新登錄的來源為 2026-12-24。

## 逐筆清單

### 1. 算力需求（2 個產品）

| 產品 | 公司 | 列名角色 | 來源 | 查閱日 | 來源支持的內容與限制 |
|---|---|---|---|---|---|
| GPU 雲端租用 | 甲骨文（ORCL） | GPU 執行個體與叢集租用 | [`oracle-oci-gpu-instances`](https://www.oracle.com/cloud/compute/gpu/) | 2026-12-24 | 已讀採用 NVIDIA 與 AMD GPU 的裸機與虛擬機租用說明；叢集規模為上限規格，未採用。 |
| GPU 雲端租用 | CoreWeave（CRWV） | GPU 雲端租用 | [`coreweave-gpu-compute`](https://www.coreweave.com/products/gpu-compute) | 2026-12-24 | 已讀 GPU 裸機租用說明；只支持服務項目存在。 |
| GPU 雲端租用 | Nebius（NBIS） | GPU 雲端租用 | [`nvidia-blackwell-ultra-partners`](https://nvidianews.nvidia.com/news/nvidia-blackwell-ultra-ai-factory-platform-paves-way-for-age-of-ai-reasoning) | 2026-12-24 | 已讀合作夥伴段落，列出伺服器品牌、代工廠與雲端業者；屬預定推出產品的業者名單，不支持出貨量或份額。 |
| 超大規模 AI 算力容量 | 微軟（MSFT） | 雲端服務與 AI 資料中心 | [`microsoft-fairwater-datacenter`](https://blogs.microsoft.com/blog/2025/09/18/inside-the-worlds-most-powerful-ai-datacenter/) | 2026-12-24 | 已讀自建 AI 資料中心與用途段落；規模敘述為公司自述，未採用。 |
| 超大規模 AI 算力容量 | 谷歌（GOOGL） | 雲端服務與自研加速器 | [`google-ironwood-tpu`](https://cloud.google.com/blog/products/compute/ironwood-tpus-and-new-axion-based-vms-for-your-ai-workloads) | 2026-12-24 | 已讀 TPU 為自研加速器及經 Google Cloud 提供的段落；效能比較未採用。 |
| 超大規模 AI 算力容量 | 亞馬遜（AMZN） | 雲端服務與自研加速器叢集 | [`aws-project-rainier`](https://www.aboutamazon.com/news/aws/aws-project-rainier-ai-trainium-chips-compute-cluster) | 2026-12-24 | 已讀 Trainium2 叢集與用途段落；晶片數量為公司自述，未採用。 |
| 超大規模 AI 算力容量 | Meta（META） | 自用 AI 運算叢集 | [`meta-ai-infrastructure-2025`](https://engineering.fb.com/2025/09/29/data-infrastructure/metas-infrastructure-evolution-and-the-advent-of-ai/) | 2026-12-24 | 已讀自建資料中心與 AI 叢集段落；只支持自用 AI 運算的角色。 |

### 2. 整櫃與組裝（8 個產品）

| 產品 | 公司 | 列名角色 | 來源 | 查閱日 | 來源支持的內容與限制 |
|---|---|---|---|---|---|
| AI 伺服器與整櫃 | 鴻海（2317.TW） | AI 伺服器與整櫃組裝 | [`nvidia-blackwell-ultra-partners`](https://nvidianews.nvidia.com/news/nvidia-blackwell-ultra-ai-factory-platform-paves-way-for-age-of-ai-reasoning) | 2026-12-24 | 已讀合作夥伴段落，列出伺服器品牌、代工廠與雲端業者；屬預定推出產品的業者名單，不支持出貨量或份額。 |
| AI 伺服器與整櫃 | 廣達（2382.TW） | AI 伺服器與整櫃組裝（雲達） | [`nvidia-blackwell-ultra-partners`](https://nvidianews.nvidia.com/news/nvidia-blackwell-ultra-ai-factory-platform-paves-way-for-age-of-ai-reasoning) | 2026-12-24 | 已讀合作夥伴段落，列出伺服器品牌、代工廠與雲端業者；屬預定推出產品的業者名單，不支持出貨量或份額。 |
| AI 伺服器與整櫃 | 緯創（3231.TW） | AI 伺服器組裝 | [`nvidia-blackwell-ultra-partners`](https://nvidianews.nvidia.com/news/nvidia-blackwell-ultra-ai-factory-platform-paves-way-for-age-of-ai-reasoning) | 2026-12-24 | 已讀合作夥伴段落，列出伺服器品牌、代工廠與雲端業者；屬預定推出產品的業者名單，不支持出貨量或份額。 |
| AI 伺服器與整櫃 | 緯穎（6669.TW） | 雲端業者用 AI 伺服器 | [`nvidia-blackwell-ultra-partners`](https://nvidianews.nvidia.com/news/nvidia-blackwell-ultra-ai-factory-platform-paves-way-for-age-of-ai-reasoning) | 2026-12-24 | 已讀合作夥伴段落，列出伺服器品牌、代工廠與雲端業者；屬預定推出產品的業者名單，不支持出貨量或份額。 |
| AI 伺服器與整櫃 | 英業達（2356.TW） | AI 伺服器組裝 | [`nvidia-blackwell-ultra-partners`](https://nvidianews.nvidia.com/news/nvidia-blackwell-ultra-ai-factory-platform-paves-way-for-age-of-ai-reasoning) | 2026-12-24 | 已讀合作夥伴段落，列出伺服器品牌、代工廠與雲端業者；屬預定推出產品的業者名單，不支持出貨量或份額。 |
| 品牌 AI 伺服器 | 戴爾（DELL） | AI 伺服器品牌 | [`nvidia-blackwell-ultra-partners`](https://nvidianews.nvidia.com/news/nvidia-blackwell-ultra-ai-factory-platform-paves-way-for-age-of-ai-reasoning) | 2026-12-24 | 已讀合作夥伴段落，列出伺服器品牌、代工廠與雲端業者；屬預定推出產品的業者名單，不支持出貨量或份額。 |
| 品牌 AI 伺服器 | 美超微（SMCI） | AI 伺服器品牌 | [`nvidia-blackwell-ultra-partners`](https://nvidianews.nvidia.com/news/nvidia-blackwell-ultra-ai-factory-platform-paves-way-for-age-of-ai-reasoning) | 2026-12-24 | 已讀合作夥伴段落，列出伺服器品牌、代工廠與雲端業者；屬預定推出產品的業者名單，不支持出貨量或份額。 |
| 品牌 AI 伺服器 | 慧與（HPE） | AI 伺服器品牌 | [`nvidia-blackwell-ultra-partners`](https://nvidianews.nvidia.com/news/nvidia-blackwell-ultra-ai-factory-platform-paves-way-for-age-of-ai-reasoning) | 2026-12-24 | 已讀合作夥伴段落，列出伺服器品牌、代工廠與雲端業者；屬預定推出產品的業者名單，不支持出貨量或份額。 |
| 品牌 AI 伺服器 | 聯想（0992.HK） | AI 伺服器品牌 | [`nvidia-blackwell-ultra-partners`](https://nvidianews.nvidia.com/news/nvidia-blackwell-ultra-ai-factory-platform-paves-way-for-age-of-ai-reasoning) | 2026-12-24 | 已讀合作夥伴段落，列出伺服器品牌、代工廠與雲端業者；屬預定推出產品的業者名單，不支持出貨量或份額。 |
| 品牌 AI 伺服器 | 技嘉（2376.TW） | AI 伺服器品牌 | [`nvidia-blackwell-ultra-partners`](https://nvidianews.nvidia.com/news/nvidia-blackwell-ultra-ai-factory-platform-paves-way-for-age-of-ai-reasoning) | 2026-12-24 | 已讀合作夥伴段落，列出伺服器品牌、代工廠與雲端業者；屬預定推出產品的業者名單，不支持出貨量或份額。 |
| 品牌 AI 伺服器 | 華碩（2357.TW） | AI 伺服器品牌 | [`nvidia-blackwell-ultra-partners`](https://nvidianews.nvidia.com/news/nvidia-blackwell-ultra-ai-factory-platform-paves-way-for-age-of-ai-reasoning) | 2026-12-24 | 已讀合作夥伴段落，列出伺服器品牌、代工廠與雲端業者；屬預定推出產品的業者名單，不支持出貨量或份額。 |
| 高速線材與線束 | 貿聯（3665.TW） | 資料中心內部線材與線束 | [`bizlink-datacenter-internal-cables`](https://www.bizlinktech.com/products/data-center-internal-cables) | 2026-12-08 | 已讀內部連接線用途與產品類別。 |
| 高速線材與線束 | 信邦（3023.TW） | 線材與連接組件 | [`sinbon-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3023&year=115&mtype=F&) | 2026-10-18 | 公開資訊觀測站電子書（115 年股東會，114 年度年報）；以 pdftotext 讀取全文，印刷頁碼與 PDF 頁碼相同。年報沒有主要產品營業比重表。 |
| 高速線材與線束 | 安費諾（APH） | 高速線材組件 | [`aph-10k-2025`](https://www.sec.gov/Archives/edgar/data/820313/000110465926013549/aph-20251231x10k.htm) | 2026-10-18 | SEC EDGAR 原文，申報日 2026-02-11、期間 2025-12-31；已讀 Item 1、1A、5、7 與收購附註相關段落。10-K 未提及液冷產品。 |
| 高速銅箔基板 | 台光電（2383.TW） | 伺服器與網通用高速板材 | [`emc-infrastructure-laminates`](https://www.emctw.com/zh-TW/applications/index/Infrastructure) | 2026-12-24 | 已讀交換機、路由器、伺服器與儲存設備用板材說明；客戶採用為公司自述，未採用。 |
| 高速銅箔基板 | 台燿（6274.TW） | 低損耗銅箔基板 | [`tuc-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=6274&year=115&mtype=F&) | 2026-12-24 | 公開資訊觀測站電子書（2025_6274_20260617F04.pdf）；以 pdftotext 擷取後查閱營業比重與 AI 伺服器、交換器用材料段落。 |
| 高速銅箔基板 | 聯茂（6213.TW） | 伺服器用超低損耗板材 | [`iteq-company-laminates`](https://www.iteq.com.tw/) | 2026-12-24 | 已讀伺服器用超低損耗板材的研發與板廠驗證段落；未載明客戶。 |
| 高速連接器與插槽 | 嘉澤（3533.TW） | 處理器插槽與高速連接器 | [`lotes-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3533&year=115&mtype=F&) | 2026-10-18 | 公開資訊觀測站電子書（115 年股東會，114 年度年報 2025_3533_20260612F04.pdf）；以 pdftotext 讀取全文，引用印刷頁碼並註 PDF 頁。客戶表抽取時欄位錯位，依金額與合計核對。 |
| 高速連接器與插槽 | 安費諾（APH） | 高速連接器 | [`aph-10k-2025`](https://www.sec.gov/Archives/edgar/data/820313/000110465926013549/aph-20251231x10k.htm) | 2026-10-18 | SEC EDGAR 原文，申報日 2026-02-11、期間 2025-12-31；已讀 Item 1、1A、5、7 與收購附註相關段落。10-K 未提及液冷產品。 |
| 液路快接頭 | 安費諾（APH） | 液冷快接頭 | [`aph-liquid-cooling-product-page`](https://amphenol-industrial.com/products/liquid-cooling-systems/) | 2026-10-18 | 官方產品頁，2026-10-18 讀取；列出 UQD、UQDB、UQD/UQDB Rev 2.0、BMQC、LQC、MQD 與 SHQD 系列。頁面無日期、無客戶或出貨說明；白皮書與型錄 PDF 未讀。 |
| 液路快接頭 | Stäubli | 通用快接頭 | [`staubli-ocp-uqd`](https://www.opencompute.org/products/543/staubli-universal-quick-disconnect-uqd) | 2026-12-24 | 已讀 OCP Accepted 產品說明，依 OCP UQD 規格設計；不支持平台採用。 |
| 伺服器多層電路板 | 金像電（2368.TW） | 伺服器與網通用電路板 | [`gce-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2368&year=115&mtype=F&) | 2026-12-24 | 公開資訊觀測站電子書（2025_2368_20260529F04.pdf）；以 pdftotext 擷取後查閱主力產品段落，伺服器與網通用板為主力產品。 |
| 伺服器多層電路板 | 健鼎（3044.TW） | 伺服器用電路板 | [`tripod-pcb-applications`](https://www.tripod-tech.com/) | 2026-12-24 | 已讀公司簡介與應用類別，伺服器／工作站為列示應用；未說明層數與客戶。 |
| 伺服器多層電路板 | TTM Technologies（TTMI） | 資料中心用電路板 | [`ttmi-10k-2025`](https://www.sec.gov/Archives/edgar/data/1116942/000119312526051976/ttmi-20251229.htm) | 2026-12-24 | 已讀 Item 1 Business 開頭，電路板製造與資料中心運算終端市場；未讀 MD&A 表格。 |
| 伺服器滑軌 | 川湖（2059.TW） | 伺服器導軌與理線機構 | [`kingslide-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2059&year=115&mtype=F&) | 2026-10-18 | 公開資訊觀測站電子書（115 年股東會，114 年度年報）；以 pdftotext 讀取全文，引用印刷頁碼並註 PDF 頁（PDF 頁減 4）。營業比重與銷售地區表抽取時欄位錯位，依合計核對。 |
| 伺服器滑軌 | 南俊國際（6584.TWO） | 伺服器滑軌 | [`repon-server-slides`](https://www.repon.com.tw/) | 2026-12-24 | 已讀 Server Slides 段落；只支持產品線存在。公司代號另以櫃買中心公司基本資料核對。 |

### 3. 運算晶片（3 個產品）

| 產品 | 公司 | 列名角色 | 來源 | 查閱日 | 來源支持的內容與限制 |
|---|---|---|---|---|---|
| AI GPU 加速器 | 輝達（NVDA） | 資料中心 GPU 平台 | [`nvda-10k-fy2026`](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm) | 2026-11-24 | 已讀封面、Item 1 Data Center／Manufacturing、Item 1A Demand／Supply、Item 7 Customer Concentration。 |
| AI GPU 加速器 | 超微（AMD） | Instinct 系列 GPU | [`oracle-oci-gpu-instances`](https://www.oracle.com/cloud/compute/gpu/) | 2026-12-24 | 已讀採用 NVIDIA 與 AMD GPU 的裸機與虛擬機租用說明；叢集規模為上限規格，未採用。 |
| AI GPU 加速器 | 英特爾（INTC） | Gaudi AI 加速器 | [`intel-gaudi-accelerators`](https://www.intel.com/content/www/us/en/products/details/processors/ai-accelerators/gaudi.html) | 2026-12-24 | 已讀產品線與資料中心訓練、推論用途；只支持產品線存在。 |
| 雲端自研加速器 | 谷歌（GOOGL） | TPU | [`google-ironwood-tpu`](https://cloud.google.com/blog/products/compute/ironwood-tpus-and-new-axion-based-vms-for-your-ai-workloads) | 2026-12-24 | 已讀 TPU 為自研加速器及經 Google Cloud 提供的段落；效能比較未採用。 |
| 雲端自研加速器 | 亞馬遜（AMZN） | Trainium | [`aws-project-rainier`](https://www.aboutamazon.com/news/aws/aws-project-rainier-ai-trainium-chips-compute-cluster) | 2026-12-24 | 已讀 Trainium2 叢集與用途段落；晶片數量為公司自述，未採用。 |
| 雲端自研加速器 | 微軟（MSFT） | Maia | [`microsoft-maia-200`](https://blogs.microsoft.com/blog/2026/01/26/maia-200-the-ai-accelerator-built-for-inference/) | 2026-12-24 | 已讀自研推論加速器與使用服務段落；效能與製程數字未採用。 |
| 雲端自研加速器 | Meta（META） | MTIA | [`meta-mtia-next-generation`](https://ai.meta.com/blog/next-generation-meta-training-inference-accelerator-AI-MTIA/) | 2026-12-24 | 已讀 MTIA 為 Meta 自有工作負載設計的段落；效能數字未採用。 |
| 客製 AI ASIC | 博通（AVGO） | 客製加速器設計與交付 | [`avgo-10k-fy2025`](https://www.sec.gov/Archives/edgar/data/1730168/000173016825000121/avgo-20251102.htm) | 2026-10-18 | SEC EDGAR 原文，申報日 2025-12-18、會計年度結束於 2025-11-02（52/53 週制）；已讀 Item 1、1A 與 MD&A 相關段落。 |
| 客製 AI ASIC | 邁威爾（MRVL） | 客製晶片設計與交付 | [`mrvl-10k-fy2026`](https://www.sec.gov/Archives/edgar/data/1835632/000183563226000011/mrvl-20260131.htm) | 2026-10-18 | SEC EDGAR 原文，申報日 2026-03-11、會計年度結束於 2026-01-31（52/53 週制）；已讀 Item 1、1A 與 MD&A 相關段落。 |
| 客製 AI ASIC | 聯發科（2454.TW） | 資料中心客製 ASIC | [`mediatek-datacenter-asic`](https://www.mediatek.com/products/data-center) | 2026-12-24 | 已讀客製 ASIC 設計與封裝整合說明；未載明客戶。 |
| 客製 AI ASIC | 世芯（3661.TW） | ASIC 設計服務 | [`twse-alchip-company-3661`](https://www.twse.com.tw/pdf/ch/3661_ch.pdf) | 2026-12-24 | 只用主要經營業務（特殊應用積體電路與系統單晶片設計）；股價欄位未採用。 |
| 客製 AI ASIC | 創意（3443.TW） | ASIC 設計與量產服務 | [`guc-asic-services`](https://www.guc-asic.com/) | 2026-12-24 | 已讀網站服務項目 ASIC Design Service 與 ASIC Production Service；未說明客戶專案。 |

### 4. 記憶體（4 個產品）

| 產品 | 公司 | 列名角色 | 來源 | 查閱日 | 來源支持的內容與限制 |
|---|---|---|---|---|---|
| HBM 高頻寬記憶體 | SK 海力士（000660.KS） | HBM DRAM 堆疊 | [`trendforce-hbm4-suppliers-2026`](https://www.trendforce.com/presscenter/news/20260213-12929.html) | 2026-12-24 | 2026-02-13 免費新聞稿，列出三家 HBM4 供應商；進度與份額是當時預估，未採用。付費報告不使用。 |
| HBM 高頻寬記憶體 | 三星電子（005930.KS） | HBM DRAM 堆疊 | [`trendforce-hbm4-suppliers-2026`](https://www.trendforce.com/presscenter/news/20260213-12929.html) | 2026-12-24 | 2026-02-13 免費新聞稿，列出三家 HBM4 供應商；進度與份額是當時預估，未採用。付費報告不使用。 |
| HBM 高頻寬記憶體 | 美光（MU） | HBM DRAM 堆疊 | [`trendforce-hbm4-suppliers-2026`](https://www.trendforce.com/presscenter/news/20260213-12929.html) | 2026-12-24 | 2026-02-13 免費新聞稿，列出三家 HBM4 供應商；進度與份額是當時預估，未採用。付費報告不使用。 |
| 伺服器 DRAM 模組 | SK 海力士（000660.KS） | 伺服器 RDIMM 模組 | [`skhynix-rdimm-product`](https://product.skhynix.com/products/dram/module/rdimm.go) | 2026-12-24 | 已讀 RDIMM 產品說明；只支持產品線存在。 |
| 伺服器 DRAM 模組 | 三星電子（005930.KS） | 伺服器 RDIMM 模組 | [`samsung-ddr-product`](https://semiconductor.samsung.com/dram/ddr/) | 2026-12-24 | 已讀 RDIMM 段落（用於伺服器平台）；只支持產品線存在，不支持客戶或出貨。 |
| 伺服器 DRAM 模組 | 美光（MU） | 伺服器 DRAM | [`trendforce-dram-revenue-4q24`](https://www.trendforce.com/presscenter/news/20250227-12492.html) | 2026-12-24 | 2025-02-27 免費新聞稿；採用 Micron 的 server DRAM 出貨敘述作為角色依據。排名與份額已過時，未採用。 |
| 伺服器 DRAM 模組 | 南亞科（2408.TW） | 伺服器 RDIMM 模組 | [`nanya-rdimm-products`](https://www.nanya.com/en/Product/List/2418/7610) | 2026-12-24 | 已讀 DDR4／DDR5 RDIMM 列表與供應狀態欄；部分料號仍標示開發中。 |
| 利基型記憶體 | 華邦電（2344.TW） | 客製化 DRAM 與 NOR Flash | [`winbond-1q26-investor-conference`](https://www.winbond.com/export/sites/winbond/about-winbond/investor/investor-conference/1Q26-investor-conference_EN_Final.pdf) | 2026-12-24 | 2026-05-05 英文簡報；以 pdftotext 擷取後查閱產品線與需求段落。CMS（客製化記憶體，原 DRAM 事業）與 Flash 為主要產品線；市佔為公司自述，未採用。 |
| 利基型記憶體 | 旺宏（2337.TW） | NOR Flash | [`macronix-nor-flash-products`](https://www.mxic.com.tw/en-us/products/NOR-Flash/Pages/default.aspx) | 2026-12-24 | 已讀產品線與應用說明；未區分伺服器用量。 |
| SSD 控制晶片 | 群聯（8299.TWO） | 控制晶片與企業級 SSD | [`phison-x200p-whitepaper`](https://www.phisonenterprise.com/wp-content/uploads/2025/12/PASCARI-X200P-Whitepaper.pdf) | 2026-12-24 | 以 pdftotext 擷取後查閱控制晶片段落；寫明資料中心 SSD 採自行設計的 X2 控制晶片。效能數字為廠商自述，未採用。 |
| SSD 控制晶片 | 慧榮（SIMO） | 企業級 SSD 控制晶片 | [`siliconmotion-enterprise-controllers`](https://www.siliconmotion.com/products/enterprise/detail) | 2026-12-24 | 已讀產品線說明；公司中英文名稱與 NasdaqGS 代號另由官網公司簡介核對。 |
| SSD 控制晶片 | 邁威爾（MRVL） | 資料中心與企業級 SSD 控制晶片 | [`mrvl-10k-fy2026`](https://www.sec.gov/Archives/edgar/data/1835632/000183563226000011/mrvl-20260131.htm) | 2026-12-24 | SEC EDGAR 原文，申報日 2026-03-11、會計年度結束於 2026-01-31（52/53 週制）；已讀 Item 1、1A 與 MD&A 相關段落。 |
