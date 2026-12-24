---
schema-version: research-v1
entity-id: product-power-control-ic
kind: product
name-zh: 電源控制晶片
aliases:
- power controller
- MCU
summary: 控制電源轉換與保護的晶片。
reviewed: '2026-10-18'
definition: 用於電源控制與管理的微控制器與 IC。
purpose: 協調轉換、保護與通訊。
boundary: 與功率開關元件分工。
adoption-conditions:
- 控制與保護驗證
bottlenecks:
- 導入時程
substitution-limits:
- 不能以汽車或工業收入填 AI 題材收入
atlas:
  name-en: Power control IC
  plain: 電源供應器裡的指揮。它決定功率元件什麼時候打開、什麼時候關上，發現過熱、過流時立刻踩煞車。
  why: 電源要做到高效率，開關時機必須算得很準。數位控制晶片可以用韌體調整，同一套硬體能配合不同機種，但也要花時間調校和驗證。伺服器電源規格變嚴時，控制晶片常和功率元件一起升級。
  watch:
  - 伺服器電源效率規格的提升
  - 數位控制取代類比控制的進度
  - 搭配新型功率元件的參考設計
  - 韌體驗證所需時間
listed-companies:
- company: company-4919-tw
  role: 數位電源控制晶片
  source:
    source-id: nuvoton-digital-power-control
    url: https://www.nuvoton.com/applications/power-energy/digital-power-control-solution/
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

用於電源控制與管理的微控制器與 IC。協調轉換、保護與通訊。

## 採用條件與限制

與功率開關元件分工。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[控制與電源管理晶片](/next?focus=role-power-control-mcu)。公司與各自的角色見本頁的「代表公司」。
