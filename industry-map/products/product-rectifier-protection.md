---
schema-version: research-v1
entity-id: product-rectifier-protection
kind: product
name-zh: 整流與保護元件
aliases:
- rectifier
- TVS
summary: 電源中整流與防護突波的元件。
reviewed: '2026-10-18'
definition: 二極體、整流器與突波保護等分離式元件。
purpose: 完成整流與電路保護。
boundary: 與功率開關、控制 IC 分工。
adoption-conditions:
- 規格與可靠度驗證
bottlenecks:
- 價格循環
substitution-limits:
- 不能由 AI 題材直接推定受惠
atlas:
  name-en: Rectifier and protection device
  plain: 電源裡的單行道和保險閥。整流元件只讓電流往一個方向走，把交流電變成直流；保護元件在突然湧進高電壓時，把多餘的電引開。
  why: 這些零件單價低、用量大，每個電源都少不了。規格較標準，供應商比較容易互相替代，因此價格常跟著景氣和庫存走；用在伺服器電源的型號，則多了可靠度與認證門檻。
  watch:
  - 伺服器電源相關型號的認證進度
  - 通路庫存與價格變化
  - 改用同步整流對二極體用量的影響
  - 車用與工業需求的消長
listed-companies:
- company: company-2481-tw
  role: 整流與保護元件
  source:
    source-id: panjit-discrete-products
    url: https://www.panjit.com.tw/
    checked: '2026-12-24'
- company: company-5425-two
  role: 整流與保護元件
  source:
    source-id: taiwan-semi-products
    url: https://www.taiwansemi.com/en/products/
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

二極體、整流器與突波保護等分離式元件。完成整流與電路保護。

## 採用條件與限制

與功率開關、控制 IC 分工。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[整流與保護元件](/next?focus=role-discrete-rectifier)。公司與各自的角色見本頁的「代表公司」。
