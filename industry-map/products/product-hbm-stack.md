---
schema-version: research-v1
entity-id: product-hbm-stack
kind: product
name-zh: HBM 高頻寬記憶體
aliases:
- HBM
- HBM4
summary: 堆疊在加速器旁、提供高頻寬的 DRAM。
reviewed: '2026-10-18'
definition: 多層 DRAM die 堆疊並連接邏輯 base die 的記憶體。
purpose: 提供加速器所需的記憶體頻寬與容量。
boundary: DRAM stack、base die 製程與 CoWoS 類封裝是不同分工；同環節公司不一定都是 HBM4 供應商。
adoption-conditions:
- 與指定加速器、封裝完成共同認證
- 容量、頻寬、功耗與熱限制在同一世代核對
bottlenecks:
- 堆疊與鍵合良率
- 封裝配合與測試
substitution-limits:
- HBM 與伺服器 DRAM、NAND 不能直接互替
atlas:
  name-en: High Bandwidth Memory (HBM)
  level: core
  plain: 把好幾片 DRAM 像蓋樓一樣往上疊，再放到運算晶片旁邊。疊起來，同樣的面積能裝更多資料；靠得近、線路又多，資料可以同時大量進出，運算晶片就不必停下來等資料。
  why: 運算晶片算得再快，資料送不進來也只能空等，所以加速器的實際效能常受記憶體頻寬限制。HBM 的堆疊、鍵合與測試都不容易，還要和指定的加速器、封裝一起通過認證，供應者很難臨時更換。記憶體廠把產線轉做 HBM，也會牽動一般 DRAM 的供給。
  watch:
  - 各家新世代 HBM 通過加速器客戶認證的先後
  - 堆疊層數增加、鍵合方式轉換時的良率
  - base die 改用邏輯製程後，記憶體廠與晶圓代工廠怎麼分工
  - 一般 DRAM 產線轉做 HBM 的幅度
listed-companies:
- company: company-000660-ks
  role: HBM DRAM 堆疊
  source:
    source-id: trendforce-hbm4-suppliers-2026
    url: https://www.trendforce.com/presscenter/news/20260213-12929.html
    checked: '2026-12-24'
- company: company-005930-ks
  role: HBM DRAM 堆疊
  source:
    source-id: trendforce-hbm4-suppliers-2026
    url: https://www.trendforce.com/presscenter/news/20260213-12929.html
    checked: '2026-12-24'
- company: company-mu
  role: HBM DRAM 堆疊
  source:
    source-id: trendforce-hbm4-suppliers-2026
    url: https://www.trendforce.com/presscenter/news/20260213-12929.html
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

多層 DRAM die 堆疊並連接邏輯 base die 的記憶體。提供加速器所需的記憶體頻寬與容量。

## 採用條件與限制

DRAM stack、base die 製程與 CoWoS 類封裝是不同分工；同環節公司不一定都是 HBM4 供應商。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[HBM 堆疊供應](/next?focus=role-hbm-stack-supply)。公司與各自的角色見本頁的「代表公司」。
