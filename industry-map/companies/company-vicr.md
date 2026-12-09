---
schema-version: research-v1
entity-id: company-vicr
kind: company
name-zh: Vicor
aliases:
- Vicor
- Vicor Corporation
summary: Vicor在產業鏈中負責高密度電源模組。
legacy-keys:
- VICR
listings:
- ticker: VICR
  market: US
  exchange: XNAS
  share-class: common stock
  valid-from: null
  valid-to: null
source-identifiers:
- provider: sec-cik
  value: '751978'
reviewed: '2026-11-24'
roles:
- segment-id: segment-power
  description: 高密度電源模組
  tier: 2
  baseline-path: ai-server/power.md
claims:
- id: vicor-nbm-and-current-multiplier-delivery
  statement: Vicor 提供中間匯流排電壓轉換模組，以及分開調節電壓與近負載轉換的模組化方案。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: vicor-nbm-datasheet
    url: https://www.vicorpower.com/documents/datasheets/ds-NBM2317S60E1560T0R-VICOR.pdf
    locator: Features／Product Description
    read-scope: 查 1/4 固定比、800 W 連續額定與高／低側電壓。
    stance: supporting
    applicable-period: 該料號 datasheet
  - source-id: vicor-vtm-095ba0-datasheet
    url: https://www.vicorpower.com/documents/datasheets/VTM48K_020_095BA0.pdf
    locator: p.1 Features、NRND
    read-scope: 查 95 A nominal、VTM 配 PRM 與 NRND。
    stance: supporting
    applicable-period: 2019-10
  - source-id: vicor-hydra-ii
    url: https://www.vicorpower.com/press-room/hydra-ii
    locator: Hydra II announcement
    read-scope: 查發布的 XPU 電源組件與 48 V 位置。
    stance: supporting
    applicable-period: 該公告
gaps: []
---

## 供應角色

高密度電源模組。

已核對的產品類別包括[高密度電源模組](/next?focus=product-power-module)。

## 商業模式

設計與製造電源產品，另有技術授權業務。
