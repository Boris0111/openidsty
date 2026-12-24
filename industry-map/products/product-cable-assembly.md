---
schema-version: research-v1
entity-id: product-cable-assembly
kind: product
name-zh: 高速線材與線束
aliases:
- cable assembly
- harness
summary: 連接板卡與系統的線材組件。
reviewed: '2026-10-18'
definition: 伺服器內部高速訊號與電力線材組件。
purpose: 連接主機板、加速器與背板。
boundary: 與連接器、主動電纜晶片分工。
adoption-conditions:
- 通道與距離驗證
bottlenecks:
- 組裝良率
substitution-limits:
- 不能由 CPO 概念推定所有銅纜被替代
atlas:
  name-en: High-speed cable and harness
  plain: 伺服器裡的血管和神經。電源線把電送到各個零件，高速線把板子和板子之間的資料接起來，讓訊號不必全部走電路板。
  why: 速度愈高，訊號在電路板上走得愈遠就愈弱，改走線材可以少損失一些。機櫃裡的線愈多，佈線、組裝和維修也愈麻煩，所以新平台有時會改用背板或無線纜設計，線材用量會跟著架構改變。
  watch:
  - 新平台採用線材還是電路板走線
  - 高速線材的客戶認證進度
  - 電源線改走更高電壓後的規格變化
  - 組裝自動化程度與良率
listed-companies:
- company: company-3665-tw
  role: 資料中心內部線材與線束
  source:
    source-id: bizlink-datacenter-internal-cables
    url: https://www.bizlinktech.com/products/data-center-internal-cables
    checked: '2026-12-08'
- company: company-3023-tw
  role: 線材與連接組件
  source:
    source-id: sinbon-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3023&year=115&mtype=F&
    checked: '2026-10-18'
- company: company-aph
  role: 高速線材組件
  source:
    source-id: aph-10k-2025
    url: https://www.sec.gov/Archives/edgar/data/820313/000110465926013549/aph-20251231x10k.htm
    checked: '2026-10-18'
claims: []
gaps:
- status: not-researched
  reason: 已有信邦、安費諾、貿聯的能力連結附原文主張（見公司頁）；具體型號、平台、客戶與其他列名公司尚未研究。
---

## 定義與用途

伺服器內部高速訊號與電力線材組件。連接主機板、加速器與背板。

## 採用條件與限制

與連接器、主動電纜晶片分工。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[高速線材與線束](/next?focus=role-cable-harness)。公司與各自的角色見本頁的「代表公司」。
