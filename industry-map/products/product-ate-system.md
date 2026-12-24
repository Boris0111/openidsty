---
schema-version: research-v1
entity-id: product-ate-system
kind: product
name-zh: 自動測試設備
aliases:
- ATE
- tester
summary: 產生測試訊號並判讀結果的測試機台。
reviewed: '2026-10-18'
definition: 執行晶片電性與功能測試的自動化設備。
purpose: 提供測試服務與晶圓廠的測試能力。
boundary: 不含探針卡、測試座與測試服務。
adoption-conditions:
- 測試項目、速度與並行度符合產品
bottlenecks:
- 設備交期與客戶資本支出
substitution-limits:
- SLT 與 ATE 互補，不能互相替代
atlas:
  name-en: Automated test equipment (ATE)
  plain: 晶片的考官。它同時給晶片很多題目，再比對答案，很快判斷這顆晶片能不能出貨。
  why: AI 晶片功能多、耗電大，要測的項目和時間都增加，需要的測試機台也跟著變多。測試程式是針對特定機台寫的，換平台要重新開發，所以設計公司選定平台後，通常會連續用好幾代產品。
  watch:
  - 每顆 AI 晶片的測試時間變化
  - HBM 與先進封裝增加的測試道次
  - 大客戶是否引進第二種測試平台
  - 系統級測試的需求
listed-companies:
- company: company-ter
  role: 自動測試設備
  source:
    source-id: teradyne-slt-technical
    url: https://www.teradyne.com/2026/08/24/slt-in-the-ai-era-validating-reliability-at-scale/
    checked: '2026-10-16'
- company: company-6857-t
  role: SoC 測試系統
  source:
    source-id: advantest-v93000
    url: https://www.advantest.com/en/products/semiconductor-test-system/soc/v93000/
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

執行晶片電性與功能測試的自動化設備。提供測試服務與晶圓廠的測試能力。

## 採用條件與限制

不含探針卡、測試座與測試服務。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[測試機台](/next?focus=role-ate-system)。公司與各自的角色見本頁的「代表公司」。
