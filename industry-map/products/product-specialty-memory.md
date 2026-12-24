---
schema-version: research-v1
entity-id: product-specialty-memory
kind: product
name-zh: 利基型記憶體
aliases:
- specialty DRAM
- NOR flash
summary: 系統中負責開機碼、緩衝等特定用途的記憶體。
reviewed: '2026-10-18'
definition: 用於韌體、緩衝或特殊介面的小容量記憶體。
purpose: 滿足系統啟動與周邊功能。
boundary: 與 AI 加速器頻寬需求的 HBM 不同。
adoption-conditions:
- 依系統用途與可靠度選型
bottlenecks:
- 價格循環與產能
substitution-limits:
- 不能以 AI 題材直接推定利基記憶體受惠
atlas:
  name-en: Specialty memory (specialty DRAM, NOR flash)
  level: advanced
  plain: 容量不大、但多數設備都會用到的記憶體。NOR Flash 斷電後仍記得內容，適合存開機程式；小容量 DRAM 則替網路、管理等周邊晶片暫存資料。一台伺服器裡，它們分散在主機板、網卡與管理模組上。
  why: 單價低，但缺了它設備就無法開機、無法出貨。這類產品多用成熟製程，大廠把產能轉向先進產品時，供給容易先變緊。需求還來自汽車、工業與消費電子，所以不能只用 AI 題材解釋它的價格。
  watch:
  - 大廠退出舊世代 DRAM 與成熟製程的時程
  - NOR Flash 與利基型 DRAM 的合約價方向
  - 供應商的擴產計畫與產能利用率
  - 伺服器韌體變大後，每台所需的 NOR 容量是否增加
listed-companies:
- company: company-2344-tw
  role: 客製化 DRAM 與 NOR Flash
  source:
    source-id: winbond-1q26-investor-conference
    url: https://www.winbond.com/export/sites/winbond/about-winbond/investor/investor-conference/1Q26-investor-conference_EN_Final.pdf
    checked: '2026-12-24'
- company: company-2337-tw
  role: NOR Flash
  source:
    source-id: macronix-nor-flash-products
    url: https://www.mxic.com.tw/en-us/products/NOR-Flash/Pages/default.aspx
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

用於韌體、緩衝或特殊介面的小容量記憶體。滿足系統啟動與周邊功能。

## 採用條件與限制

與 AI 加速器頻寬需求的 HBM 不同。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[利基型記憶體](/next?focus=role-specialty-memory)。公司與各自的角色見本頁的「代表公司」。
