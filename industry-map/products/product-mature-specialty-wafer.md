---
schema-version: research-v1
entity-id: product-mature-specialty-wafer
kind: product
name-zh: 成熟與特殊製程晶圓
aliases:
- mature node wafer
summary: 用於電源、介面、類比等晶片的晶圓。
reviewed: '2026-10-18'
definition: 以成熟或特殊製程製造的晶圓代工。
purpose: 供應周邊與電源類晶片。
boundary: 與先進邏輯晶圓的需求來源不同。
adoption-conditions:
- 製程平台與產品規格匹配
bottlenecks:
- 產能利用率
substitution-limits:
- 不能以 AI 加速器需求直接推定成熟製程受惠
atlas:
  name-en: Mature and specialty process wafer
  plain: 用較舊但很穩定的製程做的晶片，專門處理電源、感測、類比訊號這類工作。它們不追求最小，而是要耐用、便宜，或能承受較高電壓。
  why: 一台 AI 伺服器除了最先進的加速器，還要很多電源和控制晶片，缺一顆也出不了貨。成熟製程的產能比較分散，價格容易受景氣和新增產能影響，有特殊製程的工廠比較能守住客戶。
  watch:
  - 八吋與十二吋廠的產能使用率
  - 新增產能造成的價格壓力
  - 電源管理晶片的需求變化
  - 客戶因供應鏈分散而轉單的動向
listed-companies:
- company: company-2303-tw
  role: 成熟與特殊製程代工
  source:
    source-id: umc-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2303&year=115&mtype=F&
    checked: '2026-12-24'
- company: company-gfs
  role: 特殊製程代工
  source:
    source-id: gf-feature-rich-cmos
    url: https://gf.com/technology-platforms/feature-rich-cmos/
    checked: '2026-12-24'
- company: company-5347-two
  role: 八吋特殊製程代工
  source:
    source-id: vis-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=5347&year=115&mtype=F&
    checked: '2026-12-24'
- company: company-6770-tw
  role: 成熟製程與記憶體代工
  source:
    source-id: psmc-foundry-services
    url: https://www.powerchip.com/en-global/services/foundry-services
    checked: '2026-12-24'
- company: company-0981-hk
  role: 晶圓代工
  source:
    source-id: smic-foundry-platforms
    url: https://www.smics.com/en/
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

以成熟或特殊製程製造的晶圓代工。供應周邊與電源類晶片。

## 採用條件與限制

與先進邏輯晶圓的需求來源不同。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[成熟與特殊製程代工](/next?focus=role-mature-specialty-foundry)。公司與各自的角色見本頁的「代表公司」。
