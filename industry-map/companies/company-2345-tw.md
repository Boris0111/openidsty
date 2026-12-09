---
schema-version: research-v1
entity-id: company-2345-tw
kind: company
name-zh: 智邦
aliases:
- Accton
- 智邦科技
- 智邦科技股份有限公司
- Accton Technology Corporation
summary: 智邦在產業鏈中負責資料中心交換器。
legacy-keys:
- 2345.TW
listings:
- ticker: 2345.TW
  market: TW
  exchange: XTAI
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-networking
  description: 資料中心交換器
  tier: 1
  baseline-path: ai-server/networking.md
claims:
- id: as9817-64o-system-delivery
  statement: 智邦將交換 ASIC、可插拔網路埠、電源與散熱整合為資料中心交換器整機。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: accton-as9817-64o-datasheet
    url: https://www.accton.com/wp-content/uploads/2023/09/2023-036-AS9817-64O_Accton-R01-20230905-1.pdf
    locator: Key Features、Specifications
    read-scope: 已讀埠、系統晶片、機構及軟體安裝環境。
    stance: supporting
    applicable-period: E092023-AP-R01
  - source-id: accton-annual-report-2025-ir
    url: https://www.accton.com/wp-content/uploads/2026/06/2025-Annual-Report.pdf
    locator: Letter to Shareholders：R&D highlights；DLC 段
    read-scope: 已讀 51.2T／800G、102T／1.6T 的商業化進度差異。
    stance: supporting
    applicable-period: 2025 年報、OCP 2025 展示
gaps: []
---

## 供應角色

資料中心交換器。

已核對的產品類別包括[資料中心交換器](/next?focus=product-datacenter-switch)。

## 商業模式

以 ODM／JDM 模式設計製造網通設備，並提供開放式網路軟體。
