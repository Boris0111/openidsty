---
schema-version: research-v1
entity-id: company-6282-tw
kind: company
name-zh: 康舒
aliases:
- AcBel
- 康舒科技
- ACBEL
summary: 康舒在產業鏈中負責電源供應器。
legacy-keys:
- 6282.TW
listings:
- ticker: 6282.TW
  market: TW
  exchange: XTAI
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-power
  description: 電源供應器
  tier: 2
  baseline-path: ai-server/power.md
claims:
- id: acbel-33kw-listed-shelf
  statement: 康舒的機架電源方案採可熱插拔的 PSU，以電源架供應直流電。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: ocp-acbel-33kw-power-shelf
    url: https://www.opencompute.org/marketplace/facilities-physical-infrastructure/acbel-19-33kw-power-shelf/
    locator: Product Details
    read-scope: 核對 19 吋 1RU、三相輸入、50 VDC 與 5.5 kW PSU。
    stance: supporting
    applicable-period: OCP 產品頁
  - source-id: acbel-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=6282&year=115&mtype=F&
    locator: 封面及第 80 頁 市場未來之供需狀況與成長性
    read-scope: 核對 6282、公司英文名、33 kW 量產及 72 kW 開發。
    stance: supporting
    applicable-period: 114 年度年報
gaps: []
---

## 供應角色

電源供應器。

已核對的產品類別包括[電源供應器與電源架](/next?focus=product-power-shelf-psu)。

## 商業模式

製造與銷售 AC/DC 及 DC/DC 電源供應器。
