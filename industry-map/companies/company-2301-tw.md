---
schema-version: research-v1
entity-id: company-2301-tw
kind: company
name-zh: 光寶科
aliases:
- Lite-On
- 光寶
- 光寶科技
- LITEON
summary: 光寶科在產業鏈中負責伺服器電源。
legacy-keys:
- 2301.TW
listings:
- ticker: 2301.TW
  market: TW
  exchange: XTAI
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-power
  description: 伺服器電源
  tier: 1
  baseline-path: ai-server/power.md
claims:
- id: liteon-33kw-shelf-integration
  statement: 光寶科展示供機櫃整合的電源架，證據範圍為展出的系統配置。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: liteon-qct-gb300-power-integration
    url: https://www.liteon.com/en/news/press-center/content/liteon-ocp-qct-2025
    locator: OCP Global Summit／About LITEON
    read-scope: 查 33 kW、QCT、平台、展示、上市主體。
    stance: supporting
    applicable-period: 2025-10 展示
  - source-id: liteon-2026-q3-power-outlook
    url: https://www.liteon.com/en/news/press-center/content/quarterly-third-eps-2026
    locator: Outlook for Q4
    read-scope: 查量產展望和原型。
    stance: supporting
    applicable-period: 2026 Q3 outlook
- id: liteon-rack-bbu-delivery
  statement: 光寶科展示了機櫃用電池備援單元及獨立的電容備援架。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: liteon-datacloud-2025-power
    url: https://www.liteon.com/en/news/press-center/content/liteon-datacloudglobalcongress
    locator: 2025 Datacloud 產品列表
    read-scope: 查 72 kW BBU 與另一 capacitor shelf。
    stance: supporting
    applicable-period: 2025-06 活動公告
gaps: []
---

## 供應角色

伺服器電源。

已核對的產品類別包括[電源供應器與電源架](/next?focus=product-power-shelf-psu)、[機櫃電池備援單元（BBU）](/next?focus=product-rack-battery-backup)。
