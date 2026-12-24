---
schema-version: research-v1
entity-id: product-power-epitaxy-foundry
kind: product
name-zh: 功率磊晶與特殊製程
aliases:
- SiC substrate
- epitaxy
summary: 功率元件的基材、磊晶與代工。
reviewed: '2026-10-18'
definition: 碳化矽基板、功率磊晶片與寬能隙代工服務。
purpose: 支撐功率元件製造。
boundary: 與功率元件設計品牌分工。
adoption-conditions:
- 材料與製程認證
bottlenecks:
- 良率
substitution-limits:
- 寬能隙題材不等於具名 AI 電源訂單
atlas:
  name-en: Power epitaxy and specialty foundry
  plain: 功率元件的地基工程。先在基板上長一層品質很高的材料，再做成能承受高電壓的開關。有些公司專門長材料，有些公司幫別人代工整顆元件。
  why: 材料裡只要有缺陷，元件在高電壓下就容易壞掉，因此基板和磊晶品質直接影響良率與壽命。碳化矽、氮化鎵的製程和一般晶片差很多，換代工廠要重做可靠度測試；但產能一旦過剩，價格也會跌得很快。
  watch:
  - 碳化矽基板的尺寸升級與價格
  - 磊晶與代工廠的產能使用率
  - 資料中心高壓電源帶來的新需求
  - 供應商的財務狀況與產能整併
listed-companies:
- company: company-wolf
  role: 碳化矽基板與磊晶
  source:
    source-id: wolfspeed-materials
    url: https://www.wolfspeed.com/products/materials/
    checked: '2026-12-24'
- company: company-3016-tw
  role: 功率元件用磊晶
  source:
    source-id: twse-episil-precision-3016
    url: https://www.twse.com.tw/pdf/ch/3016_ch.pdf
    checked: '2026-12-24'
- company: company-3707-two
  role: 磊晶與功率元件代工
  source:
    source-id: episil-holding-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3707&year=115&mtype=F&
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

碳化矽基板、功率磊晶片與寬能隙代工服務。支撐功率元件製造。

## 採用條件與限制

與功率元件設計品牌分工。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[功率材料、磊晶與特殊製程](/next?focus=role-power-materials-process)。公司與各自的角色見本頁的「代表公司」。
