---
schema-version: research-v1
entity-id: product-server-dram-module
kind: product
name-zh: 伺服器 DRAM 模組
aliases:
- RDIMM
- server DRAM
summary: 伺服器 CPU 使用的主記憶體。
reviewed: '2026-10-18'
definition: 安裝於伺服器主機板、供 CPU 存取的 DRAM 模組。
purpose: 提供系統主記憶體容量。
boundary: 與加速器旁的 HBM 用途與封裝不同。
adoption-conditions:
- 符合平台記憶體世代與控制器規格
bottlenecks:
- 容量與頻寬世代轉換
substitution-limits:
- 不能以 HBM 需求直接推估 DIMM 需求
atlas:
  name-en: Server DRAM module (RDIMM)
  level: intro
  plain: 插在伺服器主機板上的長條記憶體，像 CPU 的工作桌面：正在處理的資料先攤在這裡，關機就清空。和一般電腦的記憶體相比，它多了暫存晶片與錯誤修正，一台機器插滿很多條也能穩定運作。
  why: 加速器旁的 HBM 容量有限，資料前處理、檢索與系統運作仍要靠 CPU 和主記憶體。生產 HBM 的記憶體廠也做伺服器 DRAM，產能怎麼分配，會同時影響兩邊的供給與價格。
  watch:
  - 伺服器 DRAM 合約價的方向，以及雲端業者是否追加訂單
  - 新 CPU 平台支援的記憶體世代與通道數
  - 高容量模組的採用比例
  - HBM 擴產是否排擠一般 DRAM 的產能
listed-companies:
- company: company-000660-ks
  role: 伺服器 RDIMM 模組
  source:
    source-id: skhynix-rdimm-product
    url: https://product.skhynix.com/products/dram/module/rdimm.go
    checked: '2026-12-24'
- company: company-005930-ks
  role: 伺服器 RDIMM 模組
  source:
    source-id: samsung-ddr-product
    url: https://semiconductor.samsung.com/dram/ddr/
    checked: '2026-12-24'
- company: company-mu
  role: 伺服器 DRAM
  source:
    source-id: trendforce-dram-revenue-4q24
    url: https://www.trendforce.com/presscenter/news/20250227-12492.html
    checked: '2026-12-24'
- company: company-2408-tw
  role: 伺服器 RDIMM 模組
  source:
    source-id: nanya-rdimm-products
    url: https://www.nanya.com/en/Product/List/2418/7610
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

安裝於伺服器主機板、供 CPU 存取的 DRAM 模組。提供系統主記憶體容量。

## 採用條件與限制

與加速器旁的 HBM 用途與封裝不同。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[伺服器 DRAM](/next?focus=role-server-dram)。公司與各自的角色見本頁的「代表公司」。
