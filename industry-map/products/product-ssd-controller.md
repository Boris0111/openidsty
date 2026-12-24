---
schema-version: research-v1
entity-id: product-ssd-controller
kind: product
name-zh: SSD 控制晶片
aliases:
- NAND controller
- SSD
summary: 管理 NAND 讀寫與錯誤修正的控制器。
reviewed: '2026-10-18'
definition: 控制 NAND 存取、壽命管理與介面的晶片。
purpose: 讓伺服器與資料中心使用固態儲存。
boundary: 不含 NAND 顆粒製造。
adoption-conditions:
- 介面世代與韌體驗證
bottlenecks:
- NAND 顆粒供給
substitution-limits:
- 不同控制器需重新驗證韌體與耐久度
atlas:
  name-en: SSD controller
  level: core
  plain: SSD 裡的管家晶片。NAND 只負責存資料，而且每一格能重寫的次數有限；控制晶片決定資料寫到哪裡、把磨損平均分散、找出並修正錯誤，再透過高速介面和伺服器交換資料。
  why: 同樣的 NAND，搭配不同的控制晶片與韌體，速度、壽命和穩定度會差很多。AI 訓練與推論要不斷讀取大量資料，儲存太慢會拖住整台機器。伺服器客戶更換控制晶片時要重新驗證韌體，因此切換供應者需要時間。
  watch:
  - 新一代 PCIe 介面的導入進度
  - 企業級 SSD 的客戶驗證與韌體成熟度
  - NAND 顆粒的供給與價格，會影響 SSD 的成本與出貨
  - 資料中心採用大容量 QLC SSD 的進度
listed-companies:
- company: company-8299-two
  role: 控制晶片與企業級 SSD
  source:
    source-id: phison-x200p-whitepaper
    url: https://www.phisonenterprise.com/wp-content/uploads/2025/12/PASCARI-X200P-Whitepaper.pdf
    checked: '2026-12-24'
- company: company-simo
  role: 企業級 SSD 控制晶片
  source:
    source-id: siliconmotion-enterprise-controllers
    url: https://www.siliconmotion.com/products/enterprise/detail
    checked: '2026-12-24'
- company: company-mrvl
  role: 資料中心與企業級 SSD 控制晶片
  source:
    source-id: mrvl-10k-fy2026
    url: https://www.sec.gov/Archives/edgar/data/1835632/000183563226000011/mrvl-20260131.htm
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

控制 NAND 存取、壽命管理與介面的晶片。讓伺服器與資料中心使用固態儲存。

## 採用條件與限制

不含 NAND 顆粒製造。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[NAND 控制晶片與模組](/next?focus=role-nand-controller)。公司與各自的角色見本頁的「代表公司」。
