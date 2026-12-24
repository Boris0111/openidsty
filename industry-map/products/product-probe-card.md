---
schema-version: research-v1
entity-id: product-probe-card
kind: product
name-zh: 探針卡
aliases:
- probe card
summary: 晶圓測試時接觸晶片的介面。
reviewed: '2026-10-18'
definition: 連接 ATE 與晶圓上 die 的接觸介面。
purpose: 在晶圓階段完成電性測試。
boundary: 不含測試機台與測試服務。
adoption-conditions:
- 接觸密度與訊號完整性驗證
bottlenecks:
- 接觸壽命與維護
substitution-limits:
- 不同產品需重新設計探針配置
atlas:
  name-en: Probe card
  plain: 測試機和晶圓之間的針床。上面有很多極細的探針，輕輕碰到晶片的接點，把測試訊號送進去再讀回來。
  why: 每一款晶片的接點位置都不同，探針卡必須重新設計，所以設計公司推出新產品時就會有需求，不必等到大量出貨。接點愈多愈密，探針的精度、耐用度和通電能力就愈難兼顧，新設計要花時間驗證。
  watch:
  - 新款 AI 晶片的設計定案數量
  - 微機電探針卡的產能與良率
  - HBM 測試對探針卡的需求
  - 關鍵零件自製的比例
listed-companies:
- company: company-6223-two
  role: 探針卡
  source:
    source-id: mpi-probe-card
    url: https://www.mpi-corporation.com/probecard/
    checked: '2026-12-24'
- company: company-form
  role: 探針卡
  source:
    source-id: form-10k-2025
    url: https://www.sec.gov/Archives/edgar/data/1039399/000103939926000009/form-20251227.htm
    checked: '2026-12-24'
- company: company-6515-tw
  role: 探針卡
  source:
    source-id: twse-winway-company-6515
    url: https://www.twse.com.tw/pdf/ch/6515_ch.pdf
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

連接 ATE 與晶圓上 die 的接觸介面。在晶圓階段完成電性測試。

## 採用條件與限制

不含測試機台與測試服務。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[探針卡與測試座](/next?focus=role-test-contact-interface)。公司與各自的角色見本頁的「代表公司」。
