---
schema-version: research-v1
entity-id: company-mksi
kind: company
name-zh: MKS
aliases:
- MKS Inc.
- MKS Instruments
- ESI
summary: MKS在產業鏈中負責提供先進載板雷射與電子製程設備。
legacy-keys: []
listings:
- ticker: MKSI
  market: US
  exchange: XNAS
  share-class: common stock
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-equipment
  description: 提供先進載板雷射與電子製程設備。
  tier: 2
  baseline-path: semiconductor/equipment.md
claims:
- id: geode-a-abf-microvia-tool
  statement: MKS 旗下 ESI 提供用於 ABF 與 FCBGA 載板介電層的雷射微孔鑽孔設備。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: mks-esi-geode-a
    url: https://www.esi.com/f/geode-a-abf-via-drilling-system
    locator: Specifications、Materials、Processes
    read-scope: 查 ABF、孔徑範圍及機台架構。
    stance: supporting
    applicable-period: Geode A 產品頁
  - source-id: mks-esi-brand
    url: https://www.mks.com/b/esi
    locator: ESI brand overview
    read-scope: 查為 MKS 旗下品牌。
    stance: supporting
    applicable-period: 查核日原廠頁
gaps: []
---

## 供應角色

提供先進載板雷射與電子製程設備。

已核對的產品類別包括[載板雷射微孔設備](/next?focus=product-substrate-laser-microvia-drill)。

## 商業模式

銷售設備及耗材，並提供售後服務。
