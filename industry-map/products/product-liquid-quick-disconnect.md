---
schema-version: research-v1
entity-id: product-liquid-quick-disconnect
kind: product
name-zh: 液路快接頭
aliases:
- quick disconnect
- UQD
summary: 液冷管路中可插拔的接頭。
reviewed: '2026-10-18'
definition: 可在維修時斷開而不漏液的液路接頭。
purpose: 讓液冷伺服器可維修與抽換。
boundary: 屬互連子角色；冷板、歧管與 CDU 屬散熱。
adoption-conditions:
- 流量、密封與相容驗證
bottlenecks:
- 漏液風險
substitution-limits:
- 不能把整個連接器清單列為快接頭供應商
atlas:
  name-en: Universal quick disconnect (UQD)
  plain: 液冷水管上的快拆接頭。維修時可以像拔插頭一樣把伺服器從水路上拆下來，接頭會自動關閉，避免冷卻液漏出。
  why: 液冷機櫃裡每台伺服器都要接進、接出水路，接頭數量多，又緊鄰昂貴的電子零件，漏一次就可能讓整櫃停機。接頭要和冷板、歧管、冷卻液一起驗證，認證時間長，短期不容易換供應商。
  watch:
  - 新平台每櫃的接頭數量與規格
  - 共通規格的接頭能否跨廠牌互換
  - 漏液與長期可靠度的驗證結果
  - 新供應商通過平台認證的進度
listed-companies:
- company: company-aph
  role: 液冷快接頭
  source:
    source-id: aph-liquid-cooling-product-page
    url: https://amphenol-industrial.com/products/liquid-cooling-systems/
    checked: '2026-10-18'
- company: company-staubli
  role: 通用快接頭
  source:
    source-id: staubli-ocp-uqd
    url: https://www.opencompute.org/products/543/staubli-universal-quick-disconnect-uqd
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 已有安費諾的能力連結附原文主張（見公司頁）；具體型號、平台、客戶與其他列名公司尚未研究。
---

## 定義與用途

可在維修時斷開而不漏液的液路接頭。讓液冷伺服器可維修與抽換。

## 採用條件與限制

屬互連子角色；冷板、歧管與 CDU 屬散熱。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[液路快接頭](/next?focus=role-liquid-quick-disconnect)。公司與各自的角色見本頁的「代表公司」。
