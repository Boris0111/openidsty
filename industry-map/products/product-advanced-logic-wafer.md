---
schema-version: research-v1
entity-id: product-advanced-logic-wafer
kind: product
name-zh: 先進邏輯晶圓
aliases:
- advanced node wafer
summary: 以先進節點製造的運算晶片晶圓。
reviewed: '2026-10-18'
definition: 以先進製程節點製造的邏輯晶圓代工。
purpose: 提供加速器與網路晶片的製造。
boundary: 封裝、測試與材料各為獨立角色。
adoption-conditions:
- 完成 tape-out 與客戶驗收
bottlenecks:
- 良率爬坡與產能
substitution-limits:
- 新節點與背面供電等變體不能無條件互換設計
atlas:
  name-en: Advanced logic wafer
  plain: 用最細緻的製程做出的運算晶片，還沒切割前是一整片圓形晶圓。電晶體做得愈小，同樣面積能放愈多，算得更快也更省電。
  why: AI 加速器和處理器都要靠先進製程。蓋一座工廠要投入巨額資金與多年時間，還要把良率練起來，不是買到機器就能生產。設計公司的晶片是針對特定製程畫的，中途換代工廠幾乎等於重新設計。
  watch:
  - 新製程的良率與量產時程
  - 先進製程產能的分配與擴廠進度
  - 海外工廠的成本與量產狀況
  - 背面供電等新結構的導入
listed-companies:
- company: company-tsmc
  role: 先進製程晶圓代工
  source:
    source-id: tsmc-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2330&year=115&mtype=F&
    checked: '2026-10-18'
- company: company-005930-ks
  role: 先進製程晶圓代工
  source:
    source-id: samsung-foundry-advanced-node
    url: https://semiconductor.samsung.com/foundry/process-technology/advanced-node/
    checked: '2026-12-24'
- company: company-intc
  role: 先進製程與晶圓代工
  source:
    source-id: intel-foundry-process
    url: https://www.intel.com/content/www/us/en/foundry/process.html
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 已有台積電的能力連結附原文主張（見公司頁）；具體型號、平台、客戶與其他列名公司尚未研究。
---

## 定義與用途

以先進製程節點製造的邏輯晶圓代工。提供加速器與網路晶片的製造。

## 採用條件與限制

封裝、測試與材料各為獨立角色。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[先進邏輯代工](/next?focus=role-advanced-logic-foundry)。公司與各自的角色見本頁的「代表公司」。
