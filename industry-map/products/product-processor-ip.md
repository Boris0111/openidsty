---
schema-version: research-v1
entity-id: product-processor-ip
kind: product
name-zh: 處理器 IP
aliases:
- CPU IP
summary: 可授權整合到晶片中的處理器設計。
reviewed: '2026-10-18'
definition: 可授權的指令集架構與處理器核心。
purpose: 讓晶片設計者整合 CPU 功能。
boundary: 與介面、記憶體 IP 分開。
adoption-conditions:
- 授權與實作驗證
bottlenecks:
- 權利金時點
substitution-limits:
- 不同架構需重寫軟體
atlas:
  name-en: Processor IP
  plain: 可以授權使用的處理器設計圖。晶片公司買下設計圖後，再加上自己的功能，就能做出專屬的處理器。
  why: 從零設計處理器要花很多年，還要有軟體願意支援它。採用成熟的授權核心，可以直接使用既有軟體。雲端公司自研處理器愈多，授權核心的需求就愈高；開放架構則提供另一種選擇，但軟體支援仍在累積。
  watch:
  - 雲端公司自研處理器的採用範圍
  - 授權金與權利金費率的調整
  - 開放架構在伺服器領域的軟體成熟度
  - 授權公司自己推出晶片對客戶關係的影響
listed-companies:
- company: company-arm
  role: 伺服器處理器核心 IP
  source:
    source-id: arm-neoverse-v3
    url: https://www.arm.com/products/silicon-ip-cpu/neoverse/neoverse-v3
    checked: '2026-12-24'
- company: company-6533-tw
  role: 嵌入式處理器核心 IP
  source:
    source-id: twse-andes-company-6533
    url: https://www.twse.com.tw/pdf/ch/6533_ch.pdf
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

可授權的指令集架構與處理器核心。讓晶片設計者整合 CPU 功能。

## 採用條件與限制

與介面、記憶體 IP 分開。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[處理器架構與核心授權](/next?focus=role-processor-ip)。公司與各自的角色見本頁的「代表公司」。
