---
schema-version: research-v1
entity-id: product-power-transistor
kind: product
name-zh: 功率電晶體
aliases:
- MOSFET
- SiC
- GaN
summary: 在電源中高速切換電流的元件。
reviewed: '2026-10-18'
definition: Si、SiC、GaN 等材料的功率開關元件。
purpose: 執行電力轉換。
boundary: 與控制晶片、整流元件與電源模組分工。
adoption-conditions:
- 拓樸與損耗驗證
bottlenecks:
- 材料與封裝
substitution-limits:
- 800VDC 架構不是每顆元件的額定電壓
atlas:
  name-en: Power transistor (Si, SiC, GaN)
  plain: 電源裡負責快速開關的閘門。每秒開關很多次，把一種電壓切成另一種電壓。材料有矽、碳化矽和氮化鎵，各有適合的電壓和速度。
  why: 開關時損失的電會變成熱。機櫃用電愈大，省下一點點損耗就愈值得，所以高壓段開始採用碳化矽，高頻段採用氮化鎵。不過新材料比較貴，也需要重新設計電路，不會一次取代全部的矽元件。
  watch:
  - 伺服器電源採用碳化矽與氮化鎵的比例
  - 高壓直流架構需要的元件規格
  - 車用需求變化對產能的影響
  - 價格競爭與新產能開出
listed-companies:
- company: company-ifx-de
  role: 矽、碳化矽與氮化鎵功率元件
  source:
    source-id: infineon-power-technical
    url: https://www.infineon.com/technology/ai/we-power-ai
    checked: '2026-10-16'
- company: company-on
  role: 分離式功率元件與模組
  source:
    source-id: onsemi-discrete-power
    url: https://www.onsemi.com/products/discrete-power-modules
    checked: '2026-12-24'
- company: company-wolf
  role: 碳化矽功率元件
  source:
    source-id: wolfspeed-power-devices
    url: https://www.wolfspeed.com/products/power/
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

Si、SiC、GaN 等材料的功率開關元件。執行電力轉換。

## 採用條件與限制

與控制晶片、整流元件與電源模組分工。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[功率開關元件](/next?focus=role-power-switch-device)。公司與各自的角色見本頁的「代表公司」。
