---
schema-version: research-v1
entity-id: company-aph
kind: company
name-zh: 安費諾
aliases:
- Amphenol
- Amphenol Corporation
summary: 安費諾在產業鏈中負責高速連接器與液冷快接頭。
legacy-keys:
- APH
listings:
- ticker: APH
  market: US
  exchange: XNYS
  share-class: Class A common stock
  valid-from: null
  valid-to: null
source-identifiers:
- provider: sec-cik
  value: '820313'
reviewed: '2026-11-24'
roles:
- segment-id: segment-interconnect
  description: 高速連接器與液冷快接頭
  tier: 1
  baseline-path: ai-server/interconnect.md
claims:
- id: it-datacom-share
  statement: 安費諾提供資訊及數據通訊用高速、電源及光纖互連產品，應用涵蓋 AI 系統。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-10-18'
  evidence:
  - source-id: aph-10k-2025
    url: https://www.sec.gov/Archives/edgar/data/820313/000110465926013549/aph-20251231x10k.htm
    locator: Item 1. Business／Markets（各終端市場段落）
    read-scope: 已讀七個終端市場段落
    stance: supporting
    applicable-period: FY2025
- id: liquid-cooling-portfolio
  statement: 安費諾的工業產品包括用於資料中心液冷管路及機櫃盲插介面的快接頭。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-10-18'
  evidence:
  - source-id: aph-liquid-cooling-product-page
    url: https://amphenol-industrial.com/products/liquid-cooling-systems/
    locator: Amphenol Industrial〈Liquid Cooling Systems〉產品頁（系列清單、Applications、OCP 段落）
    read-scope: 已讀產品頁全文；未讀連結的白皮書與型錄
    stance: supporting
    applicable-period: 2026-10-18 讀取（頁面無日期）
- id: mpo-fiber-assembly-capability
  statement: 安費諾供應單模與多模 MPO 光纖組件，包含主幹及分接線組。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: aph-mpo-cable-assemblies
    url: https://www.amphenol-fop.com/indoor-cable-assemblies/mpo-cable-assemblies
    locator: Features、Specifications
    read-scope: 已讀 8／12／24 芯、A/B/C 極性、插入與回波損耗型錄。
    stance: supporting
    applicable-period: MPO Cable Assemblies，2026-11-24 查閱
gaps: []
---

## 供應角色

高速連接器與液冷快接頭。

已核對的產品類別包括[高速連接器與插槽](/next?focus=product-high-speed-connector)、[高速線材與線束](/next?focus=product-cable-assembly)、[液路快接頭](/next?focus=product-liquid-quick-disconnect)、[資料中心光纖連接組件](/next?focus=product-fiber-cable-assembly)。

## 商業模式

提供標準與客製化互連組件。
