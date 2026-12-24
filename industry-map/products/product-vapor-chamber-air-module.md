---
schema-version: research-v1
entity-id: product-vapor-chamber-air-module
kind: product
name-zh: 均熱板與氣冷模組
aliases:
- vapor chamber
- heat sink
summary: 把晶片熱擴散到散熱鰭片的模組。
reviewed: '2026-10-18'
definition: 以均熱板、熱管與鰭片組成的氣冷散熱模組。
purpose: 在氣冷架構下帶走晶片熱量。
boundary: 與冷板等液冷元件不同。
adoption-conditions:
- 熱負載與風道驗證
bottlenecks:
- 空間與重量
substitution-limits:
- 不能作為液冷供應證據
atlas:
  name-en: Vapor chamber and air cooling module
  plain: 扁平的金屬盒裡裝了一點液體，遇熱變成蒸氣往四周跑，碰到冷的地方又變回液體。它能把晶片中央的熱快速攤平，再交給散熱鰭片和風扇帶走。
  why: 晶片的熱集中在很小的面積上，若不先攤開，鰭片再大也吹不涼。這種方案不需要水路，安裝和維修簡單，適合中等發熱量的伺服器；晶片熱量再往上時，就要改用液冷或混合設計。
  watch:
  - 伺服器平台採用氣冷與液冷的分界
  - 立體均熱板等高階設計的採用
  - 一般伺服器的汰換需求
  - 銅、鋁等材料成本
listed-companies:
- company: company-avc
  role: 均熱板與氣冷模組
  source:
    source-id: avc-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3017&year=115&mtype=F&
    checked: '2026-10-18'
- company: company-auras
  role: 均熱板與散熱模組
  source:
    source-id: auras-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3324&year=115&mtype=F&
    checked: '2026-10-18'
claims: []
gaps:
- status: not-researched
  reason: 已有奇鋐的能力連結附原文主張（見公司頁）；具體型號、平台、客戶與其他列名公司尚未研究。
---

## 定義與用途

以均熱板、熱管與鰭片組成的氣冷散熱模組。在氣冷架構下帶走晶片熱量。

## 採用條件與限制

與冷板等液冷元件不同。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[氣冷模組與均熱板](/next?focus=role-air-cooling-module)。公司與各自的角色見本頁的「代表公司」。
