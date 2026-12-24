---
schema-version: research-v1
entity-id: product-ai-gpu-accelerator
kind: product
name-zh: AI GPU 加速器
aliases:
- GPU accelerator
summary: 以大量平行運算處理訓練與推論的加速器。
reviewed: '2026-10-18'
definition: 整合運算核心、記憶體介面與互連的通用加速器晶片或模組。
purpose: 提供可程式化的通用 AI 算力。
boundary: 晶片本身不含 HBM 製造、封裝代工與整櫃整合。
adoption-conditions:
- 軟體框架與工作負載完成移植與驗證
- 封裝、HBM、供電與散熱同步就緒
bottlenecks:
- HBM 與先進封裝供給
- 整櫃供電與散熱條件
substitution-limits:
- 與客製 ASIC 的取捨依工作負載與總持有成本，不能一概而論
atlas:
  name-en: AI GPU accelerator
  plain: 專門同時做大量簡單計算的晶片。一般處理器像一位什麼都會的專家，GPU 像幾千名分工的計算員，剛好適合訓練和執行 AI 模型這種要重複做大量乘法與加法的工作。
  why: 它決定一座機房能提供多少算力，也帶動整條鏈的規格，記憶體、封裝、電源和散熱都要跟著新一代 GPU 一起升級。除了晶片本身，配套軟體也會把開發者留在同一個平台，使客戶不容易換供應商。
  watch:
  - 新平台的推出時間與規格變動
  - HBM 與先進封裝的供給能不能跟上
  - 開發軟體對其他平台的支援程度
  - 出口管制對可銷售市場的影響
listed-companies:
- company: company-nvda
  role: 資料中心 GPU 平台
  source:
    source-id: nvda-10k-fy2026
    url: https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm
    checked: '2026-11-24'
- company: company-amd
  role: Instinct 系列 GPU
  source:
    source-id: oracle-oci-gpu-instances
    url: https://www.oracle.com/cloud/compute/gpu/
    checked: '2026-12-24'
- company: company-intc
  role: Gaudi AI 加速器
  source:
    source-id: intel-gaudi-accelerators
    url: https://www.intel.com/content/www/us/en/products/details/processors/ai-accelerators/gaudi.html
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

整合運算核心、記憶體介面與互連的通用加速器晶片或模組。提供可程式化的通用 AI 算力。

## 採用條件與限制

晶片本身不含 HBM 製造、封裝代工與整櫃整合。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[商用 AI 加速器](/next?focus=role-merchant-accelerator)。公司與各自的角色見本頁的「代表公司」。
