---
schema-version: research-v1
entity-id: product-test-socket
kind: product
name-zh: 測試座
aliases:
- test socket
summary: 成品測試時承載封裝元件的介面。
reviewed: '2026-10-18'
definition: 連接封裝元件與測試板的接觸介面。
purpose: 在封裝後與系統層測試時提供接觸。
boundary: 不含測試機台與測試服務。
adoption-conditions:
- 電力、溫控與接觸壽命驗證
bottlenecks:
- 大型封裝的熱與接觸壓力
substitution-limits:
- 不同封裝尺寸需重新設計
atlas:
  name-en: Test socket
  plain: 晶片考試時坐的椅子。封裝好的晶片放進去，底下的接點就和測試機接通，考完再取出來換下一顆。
  why: AI 晶片面積大、接點多、測試時又會發熱，測試座要同時做到接觸穩定、導電良好並幫忙散熱。它會隨使用次數磨損，需要定期更換；每一款封裝尺寸也要重新開發，因此需求同時來自新產品和持續出貨。
  watch:
  - 大尺寸封裝測試座的開發進度
  - 高速訊號與大電流的測試要求
  - 測試座的使用壽命與更換頻率
  - 探針等關鍵零件的自製比例
listed-companies:
- company: company-6515-tw
  role: 封裝測試座
  source:
    source-id: winway-package-test-socket
    url: https://www.winwayglobal.com/en/products/package
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

連接封裝元件與測試板的接觸介面。在封裝後與系統層測試時提供接觸。

## 採用條件與限制

不含測試機台與測試服務。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[探針卡與測試座](/next?focus=role-test-contact-interface)。公司與各自的角色見本頁的「代表公司」。
