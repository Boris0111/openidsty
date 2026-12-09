---
schema-version: research-v1
entity-id: company-onto
kind: company
name-zh: Onto Innovation
aliases:
- Onto Innovation Inc.
- Onto
summary: Onto Innovation在產業鏈中負責供應高階載板面板曝光與封裝量測設備。
legacy-keys: []
listings:
- ticker: ONTO
  market: US
  exchange: XNYS
  share-class: common stock
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-equipment
  description: 供應高階載板面板曝光與封裝量測設備。
  tier: 2
  baseline-path: semiconductor/equipment.md
claims:
- id: jetstep-x500-substrate-exposure
  statement: Onto Innovation 提供先進 IC 載板用面板曝光設備，具備面板變形補償功能。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: onto-jetstep-x500
    url: https://ontoinnovation.com/products/jetstep-x500/
    locator: Overview、Key Features
    read-scope: 查 AICS 適用範圍及面板尺寸／厚度／翹曲考量。
    stance: supporting
    applicable-period: X500 產品頁
  - source-id: onto-fy2025-10k
    url: https://www.sec.gov/Archives/edgar/data/704532/000119312526066937/onto-20260103.htm
    locator: Item 1 Our Products、封面
    read-scope: 核對封裝光刻與股票身分。
    stance: supporting
    applicable-period: FY2025 10-K（截至 2026-01-03）
gaps: []
---

## 供應角色

供應高階載板面板曝光與封裝量測設備。

已核對的產品類別包括[載板線路曝光設備](/next?focus=product-substrate-patterning-lithography)。

## 商業模式

銷售與維護製程設備，另提供量測、檢測與軟體。
