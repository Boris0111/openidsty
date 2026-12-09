---
schema-version: research-v1
entity-id: company-mpwr
kind: company
name-zh: 芯源系統
aliases:
- Monolithic Power Systems
- MPS
- 芯源系統
summary: 芯源系統在產業鏈中負責電源管理晶片。
legacy-keys:
- MPWR
listings:
- ticker: MPWR
  market: US
  exchange: XNAS
  share-class: common stock
  valid-from: null
  valid-to: null
source-identifiers:
- provider: sec-cik
  value: '1280452'
reviewed: '2026-11-24'
roles:
- segment-id: segment-power
  description: 電源管理晶片
  tier: 1
  baseline-path: ai-server/power.md
claims:
- id: mp2965-control-delivery
  statement: MPS 提供多相 PWM 控制晶片，可搭配外部功率級與電感。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: mps-mp2965-datasheet
    url: https://www.monolithicpower.com/en/documentview/productdocument/index/version/2/document_type/Datasheet/lang/EN/sku/MP2965
    locator: Description、Figure 2
    read-scope: 查多相控制、功率級和電感分離。
    stance: supporting
    applicable-period: MP2965 datasheet
  - source-id: renesas-raa228228-datasheet
    url: https://www.renesas.com/en/document/sds/raa228228-short-form-datasheet
    locator: Figure 2
    read-scope: 類似控制器交付的可比較對象。
    stance: supporting
    applicable-period: 2021-05-17 Rev.2.0
- id: mpm3698-module-delivery
  statement: MPS 提供整合控制器、MOSFET 與電感的板端供電模組。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: mps-mpm3698-datasheet
    url: https://www.monolithicpower.com/en/documentview/productdocument/index/version/2/document_type/Datasheet/lang/en/sku/MPM3698GBH/document_id/11450/
    locator: Operation、Recommended Operating Conditions
    read-scope: 查整合及持續／峰值條件。
    stance: supporting
    applicable-period: MPM3698GBH datasheet
gaps: []
---

## 供應角色

電源管理晶片。

已核對的產品類別包括[電源管理與電壓調節晶片](/next?focus=product-pmic-voltage-regulator)、[高密度電源模組](/next?focus=product-power-module)。

## 商業模式

採 fabless 模式，透過經銷商與加值轉售商銷售電源管理產品。
