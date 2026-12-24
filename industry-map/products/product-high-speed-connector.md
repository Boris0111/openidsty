---
schema-version: research-v1
entity-id: product-high-speed-connector
kind: product
name-zh: 高速連接器與插槽
aliases:
- connector
- socket
summary: 晶片與板、板與板之間的接點。
reviewed: '2026-10-18'
definition: 處理器插槽與高速訊號連接器。
purpose: 提供高速訊號與電力的可插拔連接。
boundary: 與線束、快接頭、滑軌分工。
adoption-conditions:
- 通道與插拔驗證
bottlenecks:
- 接觸可靠度
substitution-limits:
- 料號驗證不能由供應商大類替代
atlas:
  name-en: High-speed connector and socket
  plain: 讓零件可以插拔的接點。處理器插在插槽上，板子與板子、板子與線材之間則靠連接器相接，每個接點都要同時顧到訊號、電流和插拔壽命。
  why: 接點是高速訊號最容易出問題的地方，一根針腳接觸不良就可能讓整張板子不穩。連接器和插槽通常跟著處理器平台一起設計，平台換代時要重新開模與認證，因此供應商能不能提早參與設計很重要。
  watch:
  - 新處理器平台的插槽規格與切換時間
  - 高速連接器的認證與量產良率
  - 銅、金等材料成本
  - 無線纜設計對連接器用量的影響
listed-companies:
- company: company-3533-tw
  role: 處理器插槽與高速連接器
  source:
    source-id: lotes-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3533&year=115&mtype=F&
    checked: '2026-10-18'
- company: company-aph
  role: 高速連接器
  source:
    source-id: aph-10k-2025
    url: https://www.sec.gov/Archives/edgar/data/820313/000110465926013549/aph-20251231x10k.htm
    checked: '2026-10-18'
claims: []
gaps:
- status: not-researched
  reason: 已有嘉澤、安費諾的能力連結附原文主張（見公司頁）；具體型號、平台、客戶與其他列名公司尚未研究。
---

## 定義與用途

處理器插槽與高速訊號連接器。提供高速訊號與電力的可插拔連接。

## 採用條件與限制

與線束、快接頭、滑軌分工。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[高速與處理器連接器](/next?focus=role-high-speed-connector)。公司與各自的角色見本頁的「代表公司」。
