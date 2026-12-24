---
schema-version: research-v1
entity-id: product-lithography-system
kind: product
name-zh: 微影曝光設備
aliases:
- EUV
- DUV
summary: 把光罩圖案轉到晶圓的設備。
reviewed: '2026-10-18'
definition: 以 EUV 或 DUV 光源曝光電路圖案的設備。
purpose: 決定先進節點的圖案解析能力。
boundary: 與塗佈顯影、蝕刻、量測設備分工。
adoption-conditions:
- 設施、光罩與製程完成驗收
bottlenecks:
- 交機與安裝時程
substitution-limits:
- 不同世代平台不能互相替代
atlas:
  name-en: Lithography system
  plain: 晶片廠的超精密投影機。它把光罩上的電路圖縮小，用光印到塗了感光液的晶圓上。光的波長愈短，能印的線就愈細。
  why: 電路能做多細，主要由曝光設備決定。最先進的機台零件來自很多專業供應商，組裝和裝機都要很久，晶圓廠必須提早下單。機台到貨時間會直接限制新產能什麼時候能開出來。
  watch:
  - 高數值孔徑 EUV 機台的量產導入
  - 主要晶圓廠的下單與裝機時程
  - 出口管制範圍的變動
  - 成熟製程與封裝用曝光機的需求
listed-companies:
- company: company-asml
  role: EUV 曝光設備
  source:
    source-id: asml-euv-technical
    url: https://www.asml.com/en/products/euv-lithography-systems
    checked: '2026-10-16'
- company: company-7731-t
  role: 半導體曝光設備
  source:
    source-id: nikon-semiconductor-lithography
    url: https://www.nikon.com/business/semi/
    checked: '2026-12-24'
- company: company-7751-t
  role: KrF 與封裝用曝光設備
  source:
    source-id: canon-semiconductor-lithography
    url: https://global.canon/en/product/indtech/semicon/
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

以 EUV 或 DUV 光源曝光電路圖案的設備。決定先進節點的圖案解析能力。

## 採用條件與限制

與塗佈顯影、蝕刻、量測設備分工。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[微影曝光](/next?focus=role-lithography)。公司與各自的角色見本頁的「代表公司」。
