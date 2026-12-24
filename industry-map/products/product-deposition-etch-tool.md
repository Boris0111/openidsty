---
schema-version: research-v1
entity-id: product-deposition-etch-tool
kind: product
name-zh: 沉積與蝕刻設備
aliases:
- deposition
- etch
summary: 在晶圓上成膜並刻出結構的設備。
reviewed: '2026-10-18'
definition: 執行薄膜沉積與電漿蝕刻的製程設備。
purpose: 建立電晶體與導線結構。
boundary: 與微影、濕製程與量測設備分工。
adoption-conditions:
- 指定製程驗收
bottlenecks:
- 節拍與缺陷控制
substitution-limits:
- capex 公告不等於完成驗收
atlas:
  name-en: Deposition and etch equipment
  plain: 晶圓上的加法和減法。沉積設備鋪上一層極薄的材料，蝕刻設備再把不要的部分精準挖掉，反覆很多次，就堆出立體的電路。
  why: 晶片結構愈來愈立體，要挖的洞又深又窄，沉積和蝕刻的次數也跟著增加。每一道配方都和晶圓廠共同調校，量產後不會輕易換機台，因此新製程開發階段能不能被選上，會影響之後好幾年的訂單。
  watch:
  - 新電晶體結構增加的製程道數
  - 高層數 NAND 與 HBM 的設備需求
  - 晶圓廠資本支出的調整
  - 出口管制與服務收入的變化
listed-companies:
- company: company-amat
  role: 沉積與蝕刻設備
  source:
    source-id: amat-annual-report-2025
    url: https://www.sec.gov/Archives/edgar/data/6951/000119312526027318/d54380dars.pdf
    checked: '2026-12-24'
- company: company-lrcx
  role: 沉積與蝕刻設備
  source:
    source-id: lrcx-10k-fy2026
    url: https://www.sec.gov/Archives/edgar/data/707549/000070754926000037/lrcx-20260628.htm
    checked: '2026-12-24'
- company: company-8035-t
  role: 成膜與蝕刻設備
  source:
    source-id: tel-product-lineup
    url: https://www.tel.com/product/
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

執行薄膜沉積與電漿蝕刻的製程設備。建立電晶體與導線結構。

## 採用條件與限制

與微影、濕製程與量測設備分工。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[沉積與蝕刻](/next?focus=role-deposition-etch)。公司與各自的角色見本頁的「代表公司」。
