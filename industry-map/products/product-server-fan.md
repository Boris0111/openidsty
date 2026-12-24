---
schema-version: research-v1
entity-id: product-server-fan
kind: product
name-zh: 伺服器散熱風扇
aliases:
- fan
summary: 推動空氣通過散熱模組的風扇。
reviewed: '2026-10-18'
definition: 伺服器與機櫃使用的散熱風扇。
purpose: 提供氣冷所需風量。
boundary: 與散熱模組、液冷元件分工。
adoption-conditions:
- 風量與靜壓驗證
bottlenecks:
- 功耗
substitution-limits:
- 受惠條件取決於殘餘氣冷負載
atlas:
  name-en: Server cooling fan
  plain: 伺服器裡高速轉動的風扇，把冷空氣吸進來、熱空氣推出去。機器再先進，沒裝液冷的零件還是要靠它。
  why: 風扇轉得愈快，帶走的熱愈多，但耗電和噪音也會快速增加。即使改成液冷，記憶體、電源等零件多半還是需要氣流，所以風扇不會馬上消失，只是數量和規格會隨機箱設計改變。
  watch:
  - 液冷機種保留的風扇數量
  - 高轉速風扇的耗電與壽命
  - 備援風扇與熱插拔設計
  - 軸承與馬達等零件成本
listed-companies:
- company: company-2421-tw
  role: 伺服器風扇
  source:
    source-id: sunon-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2421&year=115&mtype=F&
    checked: '2026-10-18'
- company: company-delta-electronics
  role: 散熱風扇
  source:
    source-id: delta-fan-products
    url: https://www.delta-fan.com/
    checked: '2026-12-24'
- company: company-avc
  role: 散熱風扇
  source:
    source-id: avc-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3017&year=115&mtype=F&
    checked: '2026-10-18'
claims: []
gaps:
- status: not-researched
  reason: 已有建準的能力連結附原文主張（見公司頁）；具體型號、平台、客戶與其他列名公司尚未研究。
---

## 定義與用途

伺服器與機櫃使用的散熱風扇。提供氣冷所需風量。

## 採用條件與限制

與散熱模組、液冷元件分工。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[散熱風扇](/next?focus=role-server-fan)。公司與各自的角色見本頁的「代表公司」。
