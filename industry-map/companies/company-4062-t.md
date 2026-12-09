---
schema-version: research-v1
entity-id: company-4062-t
kind: company
name-zh: Ibiden
aliases:
- IBIDEN CO., LTD.
- 揖斐電
summary: Ibiden在產業鏈中負責高階 ABF 載板主要供應者。
legacy-keys:
- 4062.T
listings:
- ticker: 4062.T
  market: JP
  exchange: XTKS
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-substrate
  description: 高階 ABF 載板主要供應者
  tier: 1
  baseline-path: ai-server/substrate.md
claims:
- id: ibiden-flip-chip-sap-and-microvia
  statement: 揖斐電供應高性能覆晶載板，採細線路與微孔互連，用於資料中心處理器。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: ibiden-flip-chip-pkg-sap
    url: https://www.ibiden.com/product/electronics/merchandise/fliptippkg/
    locator: Feature／Applications
    read-scope: 查 SAP、微孔及應用。
    stance: supporting
    applicable-period: 原廠產品頁
  - source-id: ibiden-integrated-report-2026
    url: https://www.ibiden.com/ir/items/IntegratedReport2026_en.pdf
    locator: Special Feature 1 pp.8–10
    read-scope: 查大型多層與翹曲、尺度圖。
    stance: supporting
    applicable-period: Integrated Report 2026
gaps: []
---

## 供應角色

高階 ABF 載板主要供應者。

已核對的產品類別包括[ABF 封裝載板](/next?focus=product-abf-substrate)。

## 商業模式

製造及銷售載板，並參與設計協作與驗證。
