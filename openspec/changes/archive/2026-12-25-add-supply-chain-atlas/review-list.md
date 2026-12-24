# 供應鏈圖鑑審閱清單

逐筆記錄每個產品詞條的列名公司、角色與來源。表格由地圖資料產生（`industry-map/products/*.md` 的 `listed-companies` 與 `industry-map/sources.yaml` 的 `notes`），內容與地圖一致。

判讀方式：

- 「列名」只表示公開資料顯示該公司提供這類產品，不代表客戶、量產階段、份額或逐料號的能力。
- 「來源支持的內容與限制」寫的是實際查閱的段落，沒有讀過的部分會標明。
- 查閱日沿用既有來源登錄的日期；本次新登錄的來源為 2026-12-24。

## 查過但沒有列名

| 產品 | 公司 | 原因 |
|---|---|---|
| 矽晶圓 | 中美晶（5483） | 原角色頁曾列名，但官網產品頁只看到太陽能矽晶圓；半導體矽晶圓由子公司環球晶提供，因此只列環球晶。公司頁保留。 |
| 液對液 CDU | 台達電（2308）、奇鋐（3017） | 年報都提到 CDU，但沒有說明是液對液型，先不列入這個限定液對液的產品。 |
| 變壓器 | 士林電機（1503） | 交易所資訊只寫重電機械類，沒有找到指明變壓器產品的可讀來源。 |
| 測試座 | 旺矽（6223） | 只找到探針卡的來源。 |

## 證據較弱、建議優先複核

- 世芯、嘉晶、晶心科、京元電，以及穎崴的探針卡：來源是交易所公司資訊的「主要經營業務」，只支持業務範圍，不支持特定產品規格。
- 健鼎、聯茂、強茂、順達、台達電風扇、華城：來源是官網產品分類，沒有指明資料中心或伺服器型號的規格。
- AI 整櫃、品牌伺服器的列名公司與 Nebius：來源是 NVIDIA 新聞稿的合作夥伴名單，屬預定推出產品，不支持出貨量。

## 完整性與例外

71 個產品都有圖鑑文案與至少一家列名公司，目前沒有例外。`tests/test_atlas_content.py` 要求例外必須具名並附理由；逐一移除 71 個詞條的文案或公司時，測試都會失敗並指出該產品。

## 通讀記錄（2026-12-24）

對 71 個詞條的 `plain`、`why`、`watch` 逐條檢查：

| 檢查 | 做法 | 結果 |
|---|---|---|
| 當下數值 | 掃描所有數字，再逐條閱讀 | 只剩「2.5D」這個技術名稱；自動測試設備的測試時間已改成不寫時間 |
| 無來源的客戶、量產、市佔敘述 | 掃描公司名稱與份額、供應商家數等用語，再逐條閱讀 | 文案沒有出現公司名稱。改寫交換器晶片、高速銅箔基板、磷化銦雷射晶片、嵌入式記憶體與安全 IP、載板增層介電膜、變壓器的 6 句 |
| 與產品定義、交付邊界矛盾 | 對照每個產品的 `definition` 與 `boundary` | 未發現矛盾 |
| 參考站文字 | 與 learninvest.co/industry 公開頁面比對連續 10 字以上的相同文字 | 沒有重疊 |

限制：參考站的完整圖鑑屬付費內容，沒有讀取，因此只比對公開頁面；詞條文字均為自行撰寫。`why` 是機制說明，未逐句附來源，需要引用的事實仍以 `claims` 為準。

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

### 5. 封裝與載板（6 個產品）

| 產品 | 公司 | 列名角色 | 來源 | 查閱日 | 來源支持的內容與限制 |
|---|---|---|---|---|---|
| 2.5D 中介層封裝 | 台積電（2330.TW） | CoWoS 晶圓級封裝平台 | [`tsmc-3dfabric-cowos`](https://3dfabric.tsmc.com/english/dedicatedFoundry/technology/cowos.htm) | 2026-11-24 | 晶圓級整合的三種架構與 3.5× 與 3.3× 級距。 |
| 2.5D 中介層封裝 | 日月光投控（3711.TW） | 矽中介層 2.5D 封裝 | [`ase-silicon-interposer-2p5d`](https://ase.aseglobal.com/3d-ic-packaging/) | 2026-11-24 | 矽中介層、TSV、HBM 及歷史量產自述。 |
| 2.5D 中介層封裝 | 艾克爾（AMKR） | TSV 後段與中介層封裝 | [`amkor-tsv-backend`](https://amkor.com/technology/25d-3d-tsv/) | 2026-11-24 | 晶圓薄化、TSV reveal 及 backside metallization；TSV 形成另行。 |
| ABF 封裝載板 | Ibiden（4062.T） | 覆晶封裝載板 | [`ibiden-flip-chip-pkg-sap`](https://www.ibiden.com/product/electronics/merchandise/fliptippkg/) | 2026-11-24 | SAP、微孔與 CPU／GPU 應用。 |
| ABF 封裝載板 | Shinko | 覆晶封裝載板 | [`shinko-dll-dll3-substrate`](https://www.shinko.co.jp/english/product/package/substrate/dll.php) | 2026-11-24 | CO₂／UV 微孔、SAP、堆疊 vias 及 coreless 交付。 |
| ABF 封裝載板 | 欣興（3037.TW） | 封裝載板 | [`unimicron-fy2025-mops-report`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3037&year=115&mtype=F&) | 2026-11-24 | 封面、股東報告與營運概況；載板與 PCB 並列。 |
| ABF 封裝載板 | 南電（8046.TW） | ABF 載板 | [`nan-ya-pcb-company-8046`](https://www.nanyapcb.com.tw/nypcb/english/AboutNanYaPCB/CompanyProfile/Company) | 2026-11-24 | 主要業務、ABF／PP／PCB 與公司身分。 |
| ABF 封裝載板 | 景碩（3189.TW） | 覆晶載板 | [`kinsus-fcbga-substrates-product`](https://www.kinsus.com.tw/en/product/products/products_overview) | 2026-11-24 | 覆晶載板與其他家族，產品用途區分。 |
| 覆晶與委外封裝服務 | 日月光投控（3711.TW） | 覆晶封裝服務 | [`ase-kaohsiung-flip-chip`](https://asekh.aseglobal.com/products-services/flip-chip.html) | 2026-11-24 | 覆晶的多種組裝交付及技術表。 |
| 覆晶與委外封裝服務 | 艾克爾（AMKR） | FCBGA 封裝服務 | [`amkor-fcbga-product-spec`](https://amkor.com/packaging/laminate/fcbga/) | 2026-11-24 | 封裝尺寸、凸塊、基板、節點資格與開發分列。 |
| 覆晶與委外封裝服務 | 力成（6239.TW） | 覆晶封裝服務 | [`pti-flip-chip-package-catalog`](https://www.pti.com.tw/en/service/packaging/flip-chips) | 2026-11-24 | FCBGA、FCCSP、多晶粒、BT／ETS 與封裝交付。 |
| 載板增層介電膜 | 味之素（2802.T） | ABF 增層膜 | [`aft-abf-grade-catalog`](https://www.aft-website.com/en/products/insulating_film-abf/) | 2026-11-24 | GX、GZ、GL 牌號及 PET／樹脂／保護膜結構。 |
| 載板增層介電膜 | 積水化學（4204.T） | 增層介電膜 | [`sekisui-nx-build-up-film`](https://www.sekisui.co.jp/search/detail-3585.html) | 2026-11-24 | 系列、SAP 相容性及具名客戶自述。 |
| 載板雷射微孔設備 | MKS（MKSI） | ABF 雷射鑽孔設備（ESI） | [`mks-esi-geode-a`](https://www.esi.com/f/geode-a-abf-via-drilling-system) | 2026-11-24 | ABF 30–85 μm 與系統對位、面板尺寸。 |
| 載板雷射微孔設備 | 三菱電機（6503.T） | 封裝載板雷射加工機 | [`mitsubishi-jpca-package-laser`](https://www.mitsubishielectric.co.jp/fa/events-seminars/exhibitions/2024/jpca2024/index.html) | 2026-11-24 | ML605GTF5-UVP 與 CO₂ 型號的展示及用途。 |
| 載板雷射微孔設備 | 東捷（8064.TWO） | ABF 雷射微孔設備 | [`contrel-smart-machinery-abf-microvia`](https://industry.meettaiwan.com/smartmachinery/zh-tw/product/detail/ABF-Laser-Microvia-Drilling) | 2026-11-24 | 展台列 10–50 μm、定位及速度條件。 |
| 載板線路曝光設備 | Onto Innovation（ONTO） | 面板級步進曝光機 | [`onto-jetstep-x500`](https://ontoinnovation.com/products/jetstep-x500/) | 2026-11-24 | 面板厚度與變形補償、高階 IC 載板定位。 |
| 載板線路曝光設備 | SCREEN（7735.T） | 封裝載板直寫曝光機 | [`screen-ledia-qs-package`](https://www.screen.co.jp/pe/en/info/PE240603E) | 2026-11-24 | 先進封裝載板版、解析、轉讓及上市節點。 |

### 6. 網路互連（11 個產品）

| 產品 | 公司 | 列名角色 | 來源 | 查閱日 | 來源支持的內容與限制 |
|---|---|---|---|---|---|
| 主動電纜 | Credo（CRDO） | 主動電纜整條線組 | [`credo-800g-span-osfp-brief`](https://credosemi.com/wp-content/uploads/2024/10/Credo-HiWire-SPAN-AEC-800G-CAC8XXXX1A1B-C1-Product-Brief.pdf) | 2026-11-24 | REV 100924，已讀 800G OSFP 對 OSFP-RHS、溫度、長度、BER 及料號表。 |
| 資料中心主機網路介面卡 | 輝達（NVDA） | ConnectX 網路介面卡 | [`nvidia-connectx8-hardware-specs`](https://networking-docs.nvidia.com/connectx8hw/specifications) | 2026-11-24 | 已讀 C8180 規格，主機介面、散熱、單 OSFP cage 及協定分開核對。 |
| 資料中心主機網路介面卡 | 博通（AVGO） | 乙太網路介面卡與晶片 | [`broadcom-bcm57708-nic-brief`](https://docs.broadcom.com/doc/57708-PB) | 2026-11-24 | 57708-PB103，2026-03-13。已讀網路埠、主機介面、RoCE 與料號。 |
| 資料中心主機網路介面卡 | 邁威爾（MRVL） | 乙太網路控制器與介面卡 | [`marvell-fastlinq-41000-brief`](https://www.marvell.com/content/dam/marvell/en/public-collateral/ethernet-adaptersandcontrollers/marvell-ethernet-adapters-fastlinq-41000-series-product-brief.pdf) | 2026-11-24 | Rev J，2021-11，已讀表 3 的雙埠 25／10GbE 料號，限歷史產品。 |
| 資料中心交換器 | 智邦（2345.TW） | 資料中心交換器硬體 | [`accton-as9817-64o-datasheet`](https://www.accton.com/wp-content/uploads/2023/09/2023-036-AS9817-64O_Accton-R01-20230905-1.pdf) | 2026-11-24 | E092023-AP-R01，已讀埠、晶片、ONIE、風道、PSU 與風扇規格。 |
| 資料中心交換器 | Arista（ANET） | 資料中心交換器與作業系統 | [`arista-7060x6-datasheet`](https://www.arista.com/assets/data/pdf/Datasheets/7060X6-Datasheet.pdf) | 2026-11-24 | 04-0053-08，已讀 Model Overview、EOS 與典型／最大功耗腳註。 |
| 交換器晶片 | 博通（AVGO） | Tomahawk 系列交換晶片 | [`broadcom-tomahawk-6-volume-2026`](https://investors.broadcom.com/news-releases/news-release-details/broadcom-now-shipping-worlds-first-1024-tbps-switch-production) | 2026-11-24 | 2026-03-12，已讀家族量產出貨與 SerDes。 |
| 交換器晶片 | 邁威爾（MRVL） | Teralynx 系列交換晶片 | [`marvell-teralynx-10-brief`](https://www.marvell.com/content/dam/marvell/en/public-collateral/switching/marvell-teralynx-10-data-center-ethernet-switch-product-brief.pdf) | 2026-11-24 | 已讀 overview、block diagram、Key Features 及埠組態。 |
| 資料中心光纖連接組件 | 康寧（GLW） | 預端接光纖組件 | [`corning-edge8-ge7e796glzddu030m`](https://ecatalog.corning.com/optical-communications/EMEA/en/Fiber-Optic-Cable-Assemblies/Indoor-Cable-Assemblies/Multifiber-Indoor-Cable-Assemblies/EDGE8%C2%AE-MTP%C2%AE-Trunk/p/GE7E796GLZDDU030M) | 2026-11-24 | 已讀整線纖芯、極性、彎曲半徑、安裝環境與各接頭損耗口徑。 |
| 資料中心光纖連接組件 | 安費諾（APH） | MPO 光纖組件 | [`aph-mpo-cable-assemblies`](https://www.amphenol-fop.com/indoor-cable-assemblies/mpo-cable-assemblies) | 2026-11-24 | 已讀 Features 與 Specifications，纖芯、極性與單／多模損耗級別依組件。 |
| 資料中心光纖連接組件 | 貿聯（3665.TW） | MPO 光纖組件 | [`bizlink-mpo-assemblies`](https://www.bizlinktech.com/product-categories/mpo-connectors) | 2026-11-24 | 已讀 All Products 所列 APC 光纜與 PPB 連接器，個別性能仍需料號規格。 |
| 磷化銦雷射晶片 | Lumentum（LITE） | 高速調變雷射晶片 | [`lumentum-hl13b5cp00-eml`](https://www.lumentum.com/en/products/eml-100g-pam4-cwdm-laser) | 2026-11-24 | 已讀 Overview 的晶片整合、波長、速率與合格聲明。 |
| 磷化銦雷射晶片 | Coherent（COHR） | 高速調變雷射晶片 | [`coherent-100g-200g-eml`](https://www.coherent.com/100-gbps-and-200-gbps-eml.html) | 2026-11-24 | 已讀 Description 與 Specifications 的 PAM4、CWDM、溫度與封裝選項。 |
| 磷化銦雷射晶片 | 博通（AVGO） | 光通訊雷射元件 | [`avgo-10k-fy2025`](https://www.sec.gov/Archives/edgar/data/1730168/000173016825000121/avgo-20251102.htm) | 2026-10-18 | SEC EDGAR 原文，申報日 2025-12-18、會計年度結束於 2025-11-02（52/53 週制）；已讀 Item 1、1A 與 MD&A 相關段落。 |
| 磷化銦雷射晶片 | 華星光（4979.TWO） | 雷射晶片與元件 | [`luxnet-annual-report-2025-ir`](https://www.luxnetcorp.com.tw/storage/architecture/page~103/page~123/114_4.pdf) | 2026-11-24 | 由官網公司年報索引的 114 年入口下載。已讀第 72、81、83、89 頁。 |
| 光通訊 DSP | 邁威爾（MRVL） | 光模組 PAM4 DSP | [`marvell-spica-gen2-brief`](https://www.marvell.com/content/dam/marvell/en/public-collateral/dsp/marvell-spica-gen2-product-brief.pdf) | 2026-11-24 | 2022-12 版，查閱料號、功能與適用模組架構。 |
| 光通訊 DSP | 博通（AVGO） | 光模組 DSP | [`broadcom-bcm85822-optical-dsp-brief`](https://docs.broadcom.com/doc/85822-DIE-PB) | 2026-11-24 | 85822-DIE-PB100，已讀 8:4 gearbox、整合 driver 與 FEC。 |
| 光通訊 DSP | Credo（CRDO） | 光模組 DSP | [`credo-dove-800-product`](https://credosemi.com/products/optical-dsp/dove-800/) | 2026-11-24 | 產品頁無修訂日期，已讀 Dove 80X 說明與 Dove 800 規格表。driver 配置依型號。 |
| III-V 族光通訊磊晶片 | 聯亞（3081.TWO） | 光通訊磊晶片 | [`landmark-datacenter-epiwafer`](https://www.lmoc.com.tw/index.php?id=110&index=2&lang=en&option=module&task=pageinfo) | 2026-11-24 | 已讀 DFB、VCSEL、CW、矽光子及 GaAs PD 磊晶的分類與部分加工選項。 |
| III-V 族光通訊磊晶片 | IQE | 磷化銦磊晶片 | [`iqe-inp-epiwafer`](https://www.iqep.com/products/inp/) | 2026-11-24 | 已讀 Wafer structures offered。涵蓋 InP FP、DFB、EML 與檢光磊晶。 |
| 光收發模組 | 華星光（4979.TWO） | 光收發模組 | [`luxnet-annual-report-2025-ir`](https://www.luxnetcorp.com.tw/storage/architecture/page~103/page~123/114_4.pdf) | 2026-11-24 | 由官網公司年報索引的 114 年入口下載。已讀第 72、81、83、89 頁。 |
| 光收發模組 | Credo（CRDO） | 光收發模組 | [`credo-800g-2xdr4-osfp-rhs`](https://credosemi.com/products/zeroflap-optical-transceivers/800g-2xdr4-zeroflap-transceiver-osfp-rhs/) | 2026-11-24 | 已讀 500 m 平行 SMF、MPO-12 與 PILOT／Host SDK 遙測條件。 |
| 光收發模組 | 思科（CSCO） | 光收發模組 | [`cisco-qsfp-dd800-datasheet`](https://www.cisco.com/c/en/us/products/collateral/interfaces-modules/transceiver-modules/qsfp-dd800-transceiver-modules-ds.html) | 2026-11-24 | 查閱 2026-09-21 版產品說明、表 2–5 及相容性入口，VR8 的距離採產品段落與表 3／4。 |
| 重定時與橋接晶片 | Astera Labs（ALAB） | PCIe／CXL 重定時晶片 | [`pci-sig-retimer-integrators-2026`](https://pcisig.com/developers/integrators-list?field_il_comp_product_type_value=All&keys=&order=created&sort=desc) | 2026-11-24 | 已讀 64 GT/s x16 的 CPR61664、PT6162 與日期，並對照 32 GT/s 名單。 |
| 重定時與橋接晶片 | Credo（CRDO） | PCIe 重定時晶片 | [`pci-sig-retimer-integrators-2026`](https://pcisig.com/developers/integrators-list?field_il_comp_product_type_value=All&keys=&order=created&sort=desc) | 2026-11-24 | 已讀 64 GT/s x16 的 CPR61664、PT6162 與日期，並對照 32 GT/s 名單。 |
| 重定時與橋接晶片 | 邁威爾（MRVL） | PCIe 重定時晶片 | [`marvell-alaska-p-mv-chp10160`](https://www.marvell.com/content/dam/marvell/en/public-collateral/pcie-retimers/marvell-alaska-p-gen6-16l-pcie-retimer-product-brief.pdf) | 2026-11-24 | 2024-05 版，已讀 PCIe 6 x16、64 GT/s、CXL 3.x 與通道條件。 |
| 智慧線纜模組 | Astera Labs（ALAB） | 智慧線纜模組 | [`astera-taurus-scm-brief`](https://www.asteralabs.com/wp-content/uploads/2025/05/PB_Taurus_Ethernet_Smart_Cable_Modules.pdf) | 2026-11-24 | 已讀 Description 與料號表。800G 例為 3 m 30 AWG 的線纜設計，交付為 SCM。 |

### 7. 供電（13 個產品）

| 產品 | 公司 | 列名角色 | 來源 | 查閱日 | 來源支持的內容與限制 |
|---|---|---|---|---|---|
| 設施母線槽與分接盒 | 東元電機（1504.TW） | 低壓母線槽 | [`tecobar-lb-busway`](https://www.tecobar.com.tw/en/product-396369/LV-Cast-Resin-Insulated-Busway-Copper-Busway-LB-Series.html) | 2026-11-24 | 低於 1 kV 的銅 busway，按額定及安裝條件選型。 |
| 設施母線槽與分接盒 | Vertiv（VRT） | 母線槽與分接盒 | [`vertiv-powerbar-impb-datasheet`](https://www.vertiv.com/492f82/globalassets/shared/vertiv-powerbar-impb-data-sheet-sl-70397.pdf) | 2026-11-24 | 三相 600 VAC、160–800 A、分接盒與北美規格。 |
| 資料中心開關與配電盤 | 東元電機（1504.TW） | 配電盤與開關設備 | [`teco-datacenter-solutions`](https://www.teco.com.tw/en-us/solution/data-center/) | 2026-11-24 | 區分工程、開關設備、UPS、母線與變壓器；產品和項目驗收分開。 |
| 資料中心開關與配電盤 | Vertiv（VRT） | 低壓開關設備 | [`vertiv-powerboard-lv-switchgear`](https://www.vertiv.com/en-asia/products-catalog/critical-power/switchgear/vertiv-ei-low-voltage-switchgear-iec/) | 2026-11-24 | 800–6,300 A 低壓組合、保護及分隔設計。 |
| 資料中心開關與配電盤 | 施耐德電機 | 中壓開關設備 | [`schneider-mcset-24kv-ratings`](https://productinfo.se.com/mcset_24kv_installation_guide/bqt6904400_mcset_installation-guide/English/BQT6904400_MCSeT4_Installation_Guide_DD00597955.xml/%24/TPC_MCSeT4IG_MCSeTCubicleRatingsCPT_DD00739416) | 2026-11-24 | 按中壓等級分列正常電流及短時耐受。 |
| 資料中心開關與配電盤 | 華城（1519.TW） | 配電盤與開關設備 | [`fortune-electric-products`](https://www.fortune.com.tw/) | 2026-12-24 | 已讀公司簡介與產品分類，列有變壓器、配電盤及開關設備；未載明資料中心客戶。 |
| 資料中心變壓器 | 東元電機（1504.TW） | 配電與電力變壓器 | [`teco-transformer-catalog`](https://www.teco.com.tw/en-us/products/power-transmission/transformer/) | 2026-11-24 | 區分乾式及油浸配電、150／161 kV 油浸電力用；額定為產品範圍。 |
| 資料中心變壓器 | 華城（1519.TW） | 變壓器 | [`fortune-electric-products`](https://www.fortune.com.tw/) | 2026-12-24 | 已讀公司簡介與產品分類，列有變壓器、配電盤及開關設備；未載明資料中心客戶。 |
| 資料中心變壓器 | 伊頓（ETN） | 變電站與乾式變壓器 | [`eaton-secondary-substations-guide`](https://www.eaton.com/content/dam/eaton/products/design-guides---consultant-audience/eaton-secondary-unit-substation-design-guide-dg022017en.pdf) | 2026-11-24 | 低壓側單元變電站、乾式 cast coil 與液浸比較參考。 |
| 資料中心變壓器 | 日立能源 | 乾式變壓器 | [`hitachi-energy-hidry`](https://www.hitachienergy.com/us/en/products-and-solutions/transformers/distribution-transformers/dry-type-transformers/hidry-dry-type-transformers-40-5-kv) | 2026-11-24 | 高級距乾式設備的電壓、容量和冷卻選項。 |
| 設施不斷電系統（UPS） | Vertiv（VRT） | 大型設施 UPS | [`vertiv-trinergy-ups-brochure`](https://www.vertiv.com/4a095b/globalassets/shared/vertiv-trinergy-ups-brochure-sl-71331.pdf) | 2026-11-24 | 同系列按 35°C、電壓和功率標示不同配置。 |
| 設施不斷電系統（UPS） | 台達電（2308.TW） | 模組化 UPS | [`delta-modulon-dph-ups`](https://filecenter.deltaww.com/Products/download/07/070103/Catalogue/Leaflet_UPS_DPH-300-500-600kVA_en_v3.2.pdf) | 2026-11-24 | 模組化 UPS，列分模式效率、熱插拔與額定容量。 |
| 設施不斷電系統（UPS） | 施耐德電機 | 大型設施 UPS | [`schneider-galaxy-vx-ups-modes`](https://productinfo.se.com/galaxyvx_ul/990-914303-energy-storage-system-for-ul9540-galaxy-vx-ups-and-galaxy-lithium-ion-battery-cabinets-operation/English/990-914303_EN.pdf) | 2026-11-24 | 比較雙變換、電池、靜態及外部維護旁路。 |
| 電源管理與電壓調節晶片 | 芯源系統（MPWR） | 多相電壓調節控制器 | [`mps-mp2965-datasheet`](https://www.monolithicpower.com/en/documentview/productdocument/index/version/2/document_type/Datasheet/lang/EN/sku/MP2965) | 2026-11-24 | VR13.HC／AVSBus controller，典型應用圖列外部功率級及電感。 |
| 電源管理與電壓調節晶片 | 瑞薩電子（6723.T） | 多相電壓調節控制器 | [`renesas-raa228228-datasheet`](https://www.renesas.com/en/document/sds/raa228228-short-form-datasheet) | 2026-11-24 | 16+4 智慧功率級應用圖。 |
| 電源控制晶片 | 新唐（4919.TW） | 數位電源控制晶片 | [`nuvoton-digital-power-control`](https://www.nuvoton.com/applications/power-energy/digital-power-control-solution/) | 2026-12-24 | 已讀 LLC 與圖騰柱 PFC 參考設計，目標應用含資料中心與伺服器電源；參考設計不等於量產採用。 |
| 功率磊晶與特殊製程 | Wolfspeed（WOLF） | 碳化矽基板與磊晶 | [`wolfspeed-materials`](https://www.wolfspeed.com/products/materials/) | 2026-12-24 | 已讀碳化矽基板與磊晶產品線；只支持產品線存在。 |
| 功率磊晶與特殊製程 | 嘉晶（3016.TW） | 功率元件用磊晶 | [`twse-episil-precision-3016`](https://www.twse.com.tw/pdf/ch/3016_ch.pdf) | 2026-12-24 | 只用主要經營業務（磊晶）；股價欄位未採用。 |
| 功率磊晶與特殊製程 | 漢磊（3707.TWO） | 磊晶與功率元件代工 | [`episil-holding-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3707&year=115&mtype=F&) | 2026-12-24 | 公開資訊觀測站電子書（2025_3707_20260611F04.pdf）；以 pdftotext 擷取後查閱業務內容，磊晶生產與功率分離元件代工。 |
| 高密度電源模組 | Vicor（VICR） | 匯流排轉換模組 | [`vicor-nbm-datasheet`](https://www.vicorpower.com/documents/datasheets/ds-NBM2317S60E1560T0R-VICOR.pdf) | 2026-11-24 | 非隔離雙向固定比轉換器，條件式連續功率與熱規格。 |
| 高密度電源模組 | 芯源系統（MPWR） | 整合式降壓模組 | [`mps-mpm3698-datasheet`](https://www.monolithicpower.com/en/documentview/productdocument/index/version/2/document_type/Datasheet/lang/en/sku/MPM3698GBH/document_id/11450/) | 2026-11-24 | 整合度、連續與峰值電流、功能與熱資料。 |
| 高密度電源模組 | 台達電（2308.TW） | 匯流排與負載端轉換模組 | [`delta-rbc-ubc-ai-converters`](https://brandnews.deltaww.com/en/BrandCircleDetail/12476) | 2026-11-24 | 說明中間匯流排與負載端穩壓的分工。 |
| 電源供應器與電源架 | 台達電（2308.TW） | 電源供應器與電源架 | [`delta-33kw-power-shelf`](https://www.deltaww.com/en-US/products/power-solutions) | 2026-11-24 | 產品與展示公告列 5+1、PSU 熱插拔及瞬態條件。 |
| 電源供應器與電源架 | 光寶科（2301.TW） | 機櫃電源架 | [`liteon-qct-gb300-power-integration`](https://www.liteon.com/en/news/press-center/content/liteon-ocp-qct-2025) | 2026-11-24 | 公告有兩家公司具名、33 kW power shelf 與實際展示情境。 |
| 電源供應器與電源架 | 康舒（6282.TW） | 機櫃電源架 | [`ocp-acbel-33kw-power-shelf`](https://www.opencompute.org/marketplace/facilities-physical-infrastructure/acbel-19-33kw-power-shelf/) | 2026-11-24 | 康舒提交的 19 吋 1RU 三相 AC 轉 50VDC 電源架。 |
| 電源供應器與電源架 | Vertiv（VRT） | 機櫃電源架 | [`vertiv-powerdirect-ordering-datasheet`](https://www.vertiv.com/4994f8/globalassets/products/critical-power/dc-power-systems/vertiv-powerdirect-it-rack/vertiv-powerdirect-it-rack-ds-en-na.pdf) | 2026-11-24 | 50 VDC、六顆模組及 PSS5033-21N2 訂貨資訊。 |
| 功率電晶體 | 英飛凌（IFX.DE） | 矽、碳化矽與氮化鎵功率元件 | [`infineon-power-technical`](https://www.infineon.com/technology/ai/we-power-ai) | 2026-10-16 | 已讀 Si／SiC／GaN hybrid approach 段落；不當成所有電壓區間的替代保證。 |
| 功率電晶體 | 安森美（ON） | 分離式功率元件與模組 | [`onsemi-discrete-power`](https://www.onsemi.com/products/discrete-power-modules) | 2026-12-24 | 已讀產品分類；只支持產品線存在。 |
| 功率電晶體 | Wolfspeed（WOLF） | 碳化矽功率元件 | [`wolfspeed-power-devices`](https://www.wolfspeed.com/products/power/) | 2026-12-24 | 已讀碳化矽功率元件產品線；只支持產品線存在。 |
| 機櫃電池備援單元（BBU） | 光寶科（2301.TW） | 機櫃電池備援單元 | [`liteon-datacloud-2025-power`](https://www.liteon.com/en/news/press-center/content/liteon-datacloudglobalcongress) | 2026-11-24 | 分別列 72 kW BBU、電源架及 capacitor shelf 展示。 |
| 機櫃電池備援單元（BBU） | Vertiv（VRT） | 機櫃電源內建電池備援 | [`vertiv-800vdc-power-rack-2026`](https://www.vertiv.com/en-in/about/news-and-events/news-releases/2026/vertiv-advances-800-vdc-power-architectures-to-support-growing-ai-data-center-demands/) | 2026-11-24 | 對外公布 800 VDC power rack 內建 BBU 的設計。 |
| 機櫃電池備援單元（BBU） | 順達（3211.TWO） | 伺服器備援電池模組 | [`dynapack-server-backup-battery`](https://www.dynapack.com.tw/) | 2026-12-24 | 已讀公司簡介與「伺服器備用電源電池模組」分類；未載明機櫃規格與客戶。 |
| 機櫃配電單元（rPDU） | Vertiv（VRT） | 智慧型機櫃配電單元 | [`vertiv-geist-universal-rpdu`](https://www.vertiv.com/globalassets/products/critical-power/power-distribution/vertiv-geist-rpdu---brochure.pdf) | 2026-11-24 | 指定料號的供電架構、插座和監控方式。 |
| 機櫃配電單元（rPDU） | 台達電（2308.TW） | 機櫃配電單元 | [`delta-vilink-rpdu-manual`](https://filecenter.deltaww.com/rPDU_Selector/Files/Manual-1-PDUA117BSA23500.pdf) | 2026-11-24 | 架內供電與監控功能，個別額定另查。 |
| 機櫃配電單元（rPDU） | 施耐德電機 | 計量型機櫃配電單元 | [`apc-apdu10350me-rpdu`](https://www.se.com/sg/en/product/APDU10350ME/apc-netshelter-rack-pdu-advanced-metered-3phase-22-1kw-400v-32a-or-17-3kw-415v-30a-48-outlets-iec309/) | 2026-11-24 | 三相計量 rPDU、端點與兩種額定條件。 |
| 整流與保護元件 | 強茂（2481.TW） | 整流與保護元件 | [`panjit-discrete-products`](https://www.panjit.com.tw/) | 2026-12-24 | 已讀公司簡介與二極體、控制晶片產品分類；未載明伺服器客戶。 |
| 整流與保護元件 | 台半（5425.TWO） | 整流與保護元件 | [`taiwan-semi-products`](https://www.taiwansemi.com/en/products/) | 2026-12-24 | 已讀整流器、TVS 與 ESD 保護元件分類；未載明伺服器客戶。 |

### 8. 液冷（3 個產品）

| 產品 | 公司 | 列名角色 | 來源 | 查閱日 | 來源支持的內容與限制 |
|---|---|---|---|---|---|
| 液冷冷板 | 奇鋐（3017.TW） | 液冷冷板 | [`avc-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3017&year=115&mtype=F&) | 2026-10-18 | 公開資訊觀測站電子書（115 年股東會，114 年度年報 2025_3017_20260602F04.pdf）；以 pdftotext 讀取全文，引用印刷頁碼並註 PDF 頁。 |
| 液冷冷板 | 雙鴻（3324.TW） | 液冷冷板 | [`auras-ocp-2025-reading`](https://www.auras.com.tw/News/NewsContent/14-10/en) | 2026-10-16 | 已以瀏覽器讀取 2025-10-15 新聞內文；單純 HTTP 200 僅回 JS 外殼。產品範圍、研發及出貨分開判讀，不當成 2026 出貨資料。 |
| 液冷冷板 | 建準（2421.TW） | 液冷冷板與散熱模組 | [`sunon-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2421&year=115&mtype=F&) | 2026-10-18 | 公開資訊觀測站電子書（115 年股東會，114 年度年報 2025_2421_20260525F04.pdf）；以 pdftotext 讀取全文，引用印刷頁碼並註 PDF 頁。銷售地區表抽取時欄位錯位，未引用其數字。 |
| 液對液 CDU | Vertiv（VRT） | 液對液 CDU | [`vertiv-coolchip-product-reading`](https://www.vertiv.com/en-us/products-catalog/thermal-management/high-density-solutions/vertiv-coolchip-cdu/) | 2026-10-16 | 已讀產品家族、型號表及功能；未讀需填表下載的文件。液對液與液對氣型號分開，額定能力不是場址驗收。 |
| 液對液 CDU | 雙鴻（3324.TW） | 冷卻液分配裝置 | [`auras-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3324&year=115&mtype=F&) | 2026-10-18 | 公開資訊觀測站電子書清單（115 年股東會，114 年度年報 2025_3324_20260521F04.pdf，2026-04-30 上傳）；以 pdftotext 讀取全文。頁碼以年報印刷頁碼為準，另註 PDF 頁。 |
| 機櫃歧管 | 雙鴻（3324.TW） | 分歧管 | [`auras-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3324&year=115&mtype=F&) | 2026-10-18 | 公開資訊觀測站電子書清單（115 年股東會，114 年度年報 2025_3324_20260521F04.pdf，2026-04-30 上傳）；以 pdftotext 讀取全文。頁碼以年報印刷頁碼為準，另註 PDF 頁。 |
| 機櫃歧管 | 奇鋐（3017.TW） | 機架歧管 | [`avc-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3017&year=115&mtype=F&) | 2026-10-18 | 公開資訊觀測站電子書（115 年股東會，114 年度年報 2025_3017_20260602F04.pdf）；以 pdftotext 讀取全文，引用印刷頁碼並註 PDF 頁。 |

### 9. 氣冷（2 個產品）

| 產品 | 公司 | 列名角色 | 來源 | 查閱日 | 來源支持的內容與限制 |
|---|---|---|---|---|---|
| 伺服器散熱風扇 | 建準（2421.TW） | 伺服器風扇 | [`sunon-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2421&year=115&mtype=F&) | 2026-10-18 | 公開資訊觀測站電子書（115 年股東會，114 年度年報 2025_2421_20260525F04.pdf）；以 pdftotext 讀取全文，引用印刷頁碼並註 PDF 頁。銷售地區表抽取時欄位錯位，未引用其數字。 |
| 伺服器散熱風扇 | 台達電（2308.TW） | 散熱風扇 | [`delta-fan-products`](https://www.delta-fan.com/) | 2026-12-24 | 已讀產品入口，確認風扇產品線存在；未核對伺服器型號。 |
| 伺服器散熱風扇 | 奇鋐（3017.TW） | 散熱風扇 | [`avc-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3017&year=115&mtype=F&) | 2026-10-18 | 公開資訊觀測站電子書（115 年股東會，114 年度年報 2025_3017_20260602F04.pdf）；以 pdftotext 讀取全文，引用印刷頁碼並註 PDF 頁。 |
| 均熱板與氣冷模組 | 奇鋐（3017.TW） | 均熱板與氣冷模組 | [`avc-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3017&year=115&mtype=F&) | 2026-10-18 | 公開資訊觀測站電子書（115 年股東會，114 年度年報 2025_3017_20260602F04.pdf）；以 pdftotext 讀取全文，引用印刷頁碼並註 PDF 頁。 |
| 均熱板與氣冷模組 | 雙鴻（3324.TW） | 均熱板與散熱模組 | [`auras-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3324&year=115&mtype=F&) | 2026-10-18 | 公開資訊觀測站電子書清單（115 年股東會，114 年度年報 2025_3324_20260521F04.pdf，2026-04-30 上傳）；以 pdftotext 讀取全文。頁碼以年報印刷頁碼為準，另註 PDF 頁。 |

### 10. 晶片設計（4 個產品）

| 產品 | 公司 | 列名角色 | 來源 | 查閱日 | 來源支持的內容與限制 |
|---|---|---|---|---|---|
| EDA 軟體 | 新思（SNPS） | 設計實作與簽核軟體 | [`synopsys-eda-implementation`](https://www.synopsys.com/implementation-and-signoff.html) | 2026-12-24 | 已讀數位實作與簽核工具分類；只支持產品線存在。 |
| EDA 軟體 | 益華（CDNS） | 客製與數位設計軟體 | [`cdns-annual-report-2025`](https://www.sec.gov/Archives/edgar/data/813672/000119312526124276/d934634dars.pdf) | 2026-12-24 | SEC EDGAR 原文；擷取後查閱業務說明的客製與數位設計、簽核與 IP 段落，未讀財務報表附註。 |
| EDA 軟體 | 西門子（SIE.DE） | 設計與驗證軟體 | [`siemens-eda-products`](https://eda.sw.siemens.com/en-US/) | 2026-12-24 | 已讀 EDA 產品分類；只支持產品線存在。 |
| 高速介面 IP | 新思（SNPS） | 高速介面 IP | [`synopsys-interface-ip`](https://www.synopsys.com/designware-ip/interface-ip.html) | 2026-12-24 | 已讀高速介面 IP 分類；未核對特定製程的矽驗證狀態。 |
| 高速介面 IP | 益華（CDNS） | 高速介面與記憶體介面 IP | [`cdns-annual-report-2025`](https://www.sec.gov/Archives/edgar/data/813672/000119312526124276/d934634dars.pdf) | 2026-12-24 | SEC EDGAR 原文；擷取後查閱業務說明的客製與數位設計、簽核與 IP 段落，未讀財務報表附註。 |
| 高速介面 IP | M31（6643.TWO） | 高速介面與基礎元件 IP | [`m31-ip-technical`](https://www.m31tech.com/products/) | 2026-10-16 | 公開產品入口可讀；本輪不據入口推定特定 PDK 的 silicon-proven 狀態或授權條款。 |
| 嵌入式記憶體與安全 IP | 力旺（3529.TWO） | 嵌入式記憶體與 PUF 安全 IP | [`ememory-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3529&year=115&mtype=F&) | 2026-12-24 | 公開資訊觀測站電子書（2025_3529_20260609F04.pdf）；以 pdftotext 擷取後查閱嵌入式非揮發性記憶體與 PUF 安全矽智財段落。 |
| 處理器 IP | 安謀（ARM） | 伺服器處理器核心 IP | [`arm-neoverse-v3`](https://www.arm.com/products/silicon-ip-cpu/neoverse/neoverse-v3) | 2026-12-24 | 已讀基礎設施用處理器核心 IP 說明；效能敘述未採用。 |
| 處理器 IP | 晶心科（6533.TW） | 嵌入式處理器核心 IP | [`twse-andes-company-6533`](https://www.twse.com.tw/pdf/ch/6533_ch.pdf) | 2026-12-24 | 只用主要經營業務（嵌入式微處理器核心智財）；股價欄位未採用。 |

### 11. 晶圓製造（11 個產品）

| 產品 | 公司 | 列名角色 | 來源 | 查閱日 | 來源支持的內容與限制 |
|---|---|---|---|---|---|
| 先進邏輯晶圓 | 台積電（2330.TW） | 先進製程晶圓代工 | [`tsmc-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2330&year=115&mtype=F&) | 2026-10-18 | 公開資訊觀測站電子書（115 年股東會，114 年度年報 2025_2330_20260604F04.pdf）；此版為跨頁排版（每個 PDF 頁含兩個印刷頁），以 pdftotext 閱讀順序模式重新擷取，引用 PDF 頁碼與章節。財務報表另冊，未讀。 |
| 先進邏輯晶圓 | 三星電子（005930.KS） | 先進製程晶圓代工 | [`samsung-foundry-advanced-node`](https://semiconductor.samsung.com/foundry/process-technology/advanced-node/) | 2026-12-24 | 已讀先進製程服務說明；良率與客戶未載明。 |
| 先進邏輯晶圓 | 英特爾（INTC） | 先進製程與晶圓代工 | [`intel-foundry-process`](https://www.intel.com/content/www/us/en/foundry/process.html) | 2026-12-24 | 已讀製程技術與代工服務說明；外部客戶採用未載明。 |
| 塗佈顯影設備 | 東京威力科創（8035.T） | 塗佈顯影設備 | [`tel-product-lineup`](https://www.tel.com/product/) | 2026-12-24 | 已讀塗佈顯影、成膜與蝕刻設備分類；只支持產品線存在。 |
| 塗佈顯影設備 | SCREEN（7735.T） | 塗佈顯影設備 | [`screen-spe-products`](https://www.screen.co.jp/spe/en/products) | 2026-12-24 | 已讀清洗、濕式蝕刻與塗佈顯影設備分類；只支持產品線存在。 |
| 沉積與蝕刻設備 | 應用材料（AMAT） | 沉積與蝕刻設備 | [`amat-annual-report-2025`](https://www.sec.gov/Archives/edgar/data/6951/000119312526027318/d54380dars.pdf) | 2026-12-24 | SEC EDGAR 原文；擷取後查閱半導體系統部門說明，涵蓋沉積、蝕刻、量測與檢測。未讀完整財報。 |
| 沉積與蝕刻設備 | 科林研發（LRCX） | 沉積與蝕刻設備 | [`lrcx-10k-fy2026`](https://www.sec.gov/Archives/edgar/data/707549/000070754926000037/lrcx-20260628.htm) | 2026-12-24 | SEC EDGAR 原文；擷取後查閱沉積、蝕刻與清洗的業務說明，未讀完整財報。 |
| 沉積與蝕刻設備 | 東京威力科創（8035.T） | 成膜與蝕刻設備 | [`tel-product-lineup`](https://www.tel.com/product/) | 2026-12-24 | 已讀塗佈顯影、成膜與蝕刻設備分類；只支持產品線存在。 |
| 過濾與純化材料 | 恩特格里斯（ENTG） | 過濾與純化產品 | [`entegris-materials-technical`](https://www.entegris.com/en/home/our-science/by-solution-area/contamination-control.html) | 2026-10-16 | 已讀 purification／filtration 與 contamination control 範圍；廠商能力描述不等於指定客戶材料認證。 |
| 量測與缺陷檢測設備 | 科磊（KLAC） | 檢測與量測設備 | [`klac-10k-fy2026`](https://www.sec.gov/Archives/edgar/data/319201/000031920126000027/klac-20260630.htm) | 2026-12-24 | SEC EDGAR 原文；擷取後查閱檢測與量測的業務說明，未讀完整財報。 |
| 量測與缺陷檢測設備 | Onto Innovation（ONTO） | 量測與檢測設備 | [`onto-product-lineup`](https://ontoinnovation.com/products) | 2026-12-24 | 已讀量測與檢測產品分類；只支持產品線存在。 |
| 量測與缺陷檢測設備 | 應用材料（AMAT） | 量測與檢測設備 | [`amat-annual-report-2025`](https://www.sec.gov/Archives/edgar/data/6951/000119312526027318/d54380dars.pdf) | 2026-12-24 | SEC EDGAR 原文；擷取後查閱半導體系統部門說明，涵蓋沉積、蝕刻、量測與檢測。未讀完整財報。 |
| 微影曝光設備 | 艾司摩爾（ASML） | EUV 曝光設備 | [`asml-euv-technical`](https://www.asml.com/en/products/euv-lithography-systems) | 2026-10-16 | 已讀 NXE／EXE 及 numerical aperture 分工；預期時程不是每家晶圓廠已驗收證據。 |
| 微影曝光設備 | Nikon（7731.T） | 半導體曝光設備 | [`nikon-semiconductor-lithography`](https://www.nikon.com/business/semi/) | 2026-12-24 | 已讀半導體曝光設備產品分類；未核對光源種類與節點規格。 |
| 微影曝光設備 | Canon（7751.T） | KrF 與封裝用曝光設備 | [`canon-semiconductor-lithography`](https://global.canon/en/product/indtech/semicon/) | 2026-12-24 | 已讀 KrF 與先進封裝用曝光機的產品名稱；未核對規格與客戶。 |
| 成熟與特殊製程晶圓 | 聯電（2303.TW） | 成熟與特殊製程代工 | [`umc-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2303&year=115&mtype=F&) | 2026-12-24 | 公開資訊觀測站電子書（2025_2303_20260527F04.pdf）；以 pdftotext 擷取後查閱晶圓代工與特殊製程段落，未讀財報附註。 |
| 成熟與特殊製程晶圓 | 格羅方德（GFS） | 特殊製程代工 | [`gf-feature-rich-cmos`](https://gf.com/technology-platforms/feature-rich-cmos/) | 2026-12-24 | 已讀 Feature-rich CMOS 平台與應用說明；未載明客戶。 |
| 成熟與特殊製程晶圓 | 世界先進（5347.TWO） | 八吋特殊製程代工 | [`vis-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=5347&year=115&mtype=F&) | 2026-12-24 | 公開資訊觀測站電子書（2025_5347_20260528F04.pdf）；以 pdftotext 擷取後查閱八吋晶圓代工與電源管理段落。 |
| 成熟與特殊製程晶圓 | 力積電（6770.TW） | 成熟製程與記憶體代工 | [`psmc-foundry-services`](https://www.powerchip.com/en-global/services/foundry-services) | 2026-12-24 | 已讀代工服務項目；未載明客戶與產能。 |
| 成熟與特殊製程晶圓 | 中芯國際（0981.HK） | 晶圓代工 | [`smic-foundry-platforms`](https://www.smics.com/en/) | 2026-12-24 | 已讀晶圓代工與類比、電源、嵌入式記憶體等平台；未載明節點良率。 |
| 光阻 | 東京應化（4186.T） | 半導體光阻 | [`tok-photoresist-products`](https://www.tok.co.jp/eng/products/semiconductor-pre) | 2026-12-24 | 已讀半導體前段用光阻分類；只支持產品線存在。 |
| 光阻 | JSR | 半導體光阻 | [`jsr-electronic-materials`](https://www.jsr.co.jp/jsr_e/products/em/) | 2026-12-24 | 已讀微影材料產品分類。公司已於 2024 年下市，因此不列代號。 |
| 光阻 | 信越化學（4063.T） | 半導體光阻 | [`shinetsu-electronics-materials`](https://www.shinetsu.co.jp/en/products/electronics-materials/) | 2026-12-24 | 已讀矽晶圓與光阻產品分類；只支持產品線存在。 |
| 矽晶圓 | 信越化學（4063.T） | 半導體矽晶圓 | [`shinetsu-electronics-materials`](https://www.shinetsu.co.jp/en/products/electronics-materials/) | 2026-12-24 | 已讀矽晶圓與光阻產品分類；只支持產品線存在。 |
| 矽晶圓 | SUMCO（3436.T） | 半導體矽晶圓 | [`sumco-products`](https://www.sumcosi.com/english/products/) | 2026-12-24 | 已讀矽晶圓產品分類；只支持產品線存在。 |
| 矽晶圓 | 環球晶（6488.TWO） | 半導體矽晶圓 | [`globalwafers-products`](https://www.sas-globalwafers.com/en/products/) | 2026-12-24 | 已讀拋光、磊晶、退火與擴散晶圓分類；只支持產品線存在。 |
| 製程特殊氣體 | 林德（LIN） | 電子產業用氣體 | [`linde-electronics-gases`](https://www.linde-gas.com/en/industries/electronics/index.html) | 2026-12-24 | 已讀電子產業用氣體與濕式化學品說明；未載明客戶。 |
| 濕製程設備 | 弘塑（3131.TWO） | 濕製程設備 | [`gptc-wet-process`](https://www.gptc.com.tw/) | 2026-12-24 | 已讀濕製程設備產品說明；未載明客戶。 |
| 濕製程設備 | 辛耘（3583.TW） | 自製濕製程設備 | [`scientech-wet-process`](https://www.scientech.com.tw/) | 2026-12-24 | 已讀自製濕製程設備說明；代理產品未列入。 |
| 濕製程設備 | SCREEN（7735.T） | 晶圓清洗設備 | [`screen-spe-products`](https://www.screen.co.jp/spe/en/products) | 2026-12-24 | 已讀清洗、濕式蝕刻與塗佈顯影設備分類；只支持產品線存在。 |

### 12. 晶片測試（4 個產品）

| 產品 | 公司 | 列名角色 | 來源 | 查閱日 | 來源支持的內容與限制 |
|---|---|---|---|---|---|
| 自動測試設備 | 泰瑞達（TER） | 自動測試設備 | [`teradyne-slt-technical`](https://www.teradyne.com/2026/08/24/slt-in-the-ai-era-validating-reliability-at-scale/) | 2026-10-16 | 已讀 SLT 與 ATE 互補、電力／熱與互連失效範圍；未核實所有廠商客戶或收入。 |
| 自動測試設備 | 愛德萬測試（6857.T） | SoC 測試系統 | [`advantest-v93000`](https://www.advantest.com/en/products/semiconductor-test-system/soc/v93000/) | 2026-12-24 | 已讀 SoC 測試平台說明；客戶與份額未採用。 |
| 晶片測試服務 | 京元電（2449.TW） | 積體電路測試服務 | [`twse-kyec-company-2449`](https://www.twse.com.tw/pdf/ch/2449_ch.pdf) | 2026-12-24 | 只用主要經營業務（含積體電路測試）；股價欄位未採用。 |
| 晶片測試服務 | 欣銓（3264.TWO） | 晶圓測試 | [`ardentec-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3264&year=115&mtype=F&) | 2026-12-24 | 公開資訊觀測站電子書（2025_3264_20260528F04.pdf）；以 pdftotext 擷取後查閱晶圓測試服務段落。 |
| 晶片測試服務 | 日月光投控（3711.TW） | 封裝與測試服務 | [`ase-20f-2025`](https://www.sec.gov/Archives/edgar/data/1122411/000119312526135585/d50802d20f.htm) | 2026-10-18 | SEC EDGAR 原文，申報日 2026-04-01、期間 2025-12-31；已讀 Item 3 風險、Item 4 業務與 Item 5 營運結果相關段落。中文股東會年報已下載，但 112 頁中 98 頁因字型編碼無法擷取文字，改以 20-F 為主。 |
| 晶片測試服務 | 力成（6239.TW） | 封裝與測試服務 | [`pti-annual-report-2025`](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=6239&year=115&mtype=F&) | 2026-10-19 | 公開資訊觀測站電子書（115 年股東會，114 年度年報）；以 pdftotext 讀取全文，引用印刷頁碼並註 PDF 頁（PDF 頁減 4）；營業比重與進銷貨表以 -table 模式核對。 |
| 晶片測試服務 | 艾克爾（AMKR） | 封裝與測試服務 | [`amkr-10k-2025`](https://www.sec.gov/Archives/edgar/data/1047127/000104712726000014/amkr-20251231.htm) | 2026-10-19 | SEC EDGAR 原文，申報日 2026-02-20、期間 2025-12-31；已讀 Item 1、1A 與 MD&A 相關段落。 |
| 探針卡 | 旺矽（6223.TWO） | 探針卡 | [`mpi-probe-card`](https://www.mpi-corporation.com/probecard/) | 2026-12-24 | 已讀探針卡產品分類；只支持產品線存在。 |
| 探針卡 | FormFactor（FORM） | 探針卡 | [`form-10k-2025`](https://www.sec.gov/Archives/edgar/data/1039399/000103939926000009/form-20251227.htm) | 2026-12-24 | SEC EDGAR 原文；擷取後查閱探針卡業務說明，未讀完整財報。 |
| 探針卡 | 穎崴（6515.TW） | 探針卡 | [`twse-winway-company-6515`](https://www.twse.com.tw/pdf/ch/6515_ch.pdf) | 2026-12-24 | 只用主要經營業務（半導體測試介面、探針卡、溫控模組）；股價欄位未採用。 |
| 測試座 | 穎崴（6515.TW） | 封裝測試座 | [`winway-package-test-socket`](https://www.winwayglobal.com/en/products/package) | 2026-12-24 | 已讀 HyperSocket 與同軸測試座產品說明；未載明客戶。 |
