---
schema-version: research-v1
entity-id: product-eda-software
kind: product
name-zh: EDA 軟體
aliases:
- EDA
summary: 設計與驗證晶片的軟體工具。
reviewed: '2026-10-18'
definition: 涵蓋邏輯設計、模擬、驗證與實體實作的軟體。
purpose: 讓設計團隊完成 tape-out。
boundary: 與 IP 授權、設計服務分開。
adoption-conditions:
- 工具與 PDK 認證
bottlenecks:
- 設計收斂
substitution-limits:
- 訂閱收入與設計成功率不能互推
atlas:
  name-en: Electronic design automation (EDA) software
  plain: 設計晶片用的專業軟體，角色像建築師的繪圖與結構計算工具。現代晶片裡的電晶體多到不可能用手畫，從排線路到檢查錯誤，都要靠它完成。
  why: 晶片一旦送去製造，發現錯誤就要重做光罩，代價很高，因此設計公司很依賴經過晶圓廠認證的工具。工程師花多年熟悉一套流程，換工具的風險大，廠商通常以多年合約授權，收入也比晶片銷售平穩。
  watch:
  - 先進製程設計工具的認證進度
  - AI 輔助設計功能的採用與收費方式
  - 出口管制對可服務市場的影響
  - 大型雲端公司自研晶片帶來的授權需求
listed-companies:
- company: company-snps
  role: 設計實作與簽核軟體
  source:
    source-id: synopsys-eda-implementation
    url: https://www.synopsys.com/implementation-and-signoff.html
    checked: '2026-12-24'
- company: company-cdns
  role: 客製與數位設計軟體
  source:
    source-id: cdns-annual-report-2025
    url: https://www.sec.gov/Archives/edgar/data/813672/000119312526124276/d934634dars.pdf
    checked: '2026-12-24'
- company: company-siemens
  role: 設計與驗證軟體
  source:
    source-id: siemens-eda-products
    url: https://eda.sw.siemens.com/en-US/
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

涵蓋邏輯設計、模擬、驗證與實體實作的軟體。讓設計團隊完成 tape-out。

## 採用條件與限制

與 IP 授權、設計服務分開。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[EDA 設計與驗證工具](/next?focus=role-eda-tools)。公司與各自的角色見本頁的「代表公司」。
