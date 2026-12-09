---
schema-version: research-v1
entity-id: company-2802-t
kind: company
name-zh: 味之素
aliases:
- Ajinomoto
- Ajinomoto Co., Inc.
summary: 味之素在產業鏈中負責透過精細化學子公司 AFT 供應載板增層介電膜。
legacy-keys: []
listings:
- ticker: 2802.T
  market: JP
  exchange: XTKS
  share-class: common stock
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-materials
  description: 透過精細化學子公司 AFT 供應載板增層介電膜。
  tier: 2
  baseline-path: semiconductor/materials.md
claims:
- id: aft-abf-grade-delivery
  statement: 味之素集團透過 Ajinomoto Fine-Techno 供應用於載板增層的 ABF 介電膜。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: aft-abf-grade-catalog
    url: https://www.aft-website.com/en/products/insulating_film-abf/
    locator: Variety/grade、Composition、Instructions for use
    read-scope: 讀 GX-T31、GZ-41、GL-102、壓合後加工位置。
    stance: supporting
    applicable-period: 產品型錄，查核日
  - source-id: ajinomoto-aft-company-and-abf
    url: https://www.ajinomoto.co.jp/company/en/presscenter/press/detail/g2016_04_13.html
    locator: Equity ownership／About ABF
    read-scope: 核對 AFT 由味之素持有及 varnish／膜生產分工。
    stance: supporting
    applicable-period: 2016 年公告
gaps: []
---

## 供應角色

透過精細化學子公司 AFT 供應載板增層介電膜。

已核對的產品類別包括[載板增層介電膜](/next?focus=product-substrate-build-up-dielectric)。

## 商業模式

透過精細化學部門生產樹脂及薄膜材料。
