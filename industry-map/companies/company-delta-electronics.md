---
schema-version: research-v1
entity-id: company-delta-electronics
kind: company
name-zh: 台達電
aliases:
- Delta Electronics
- 台達
- 台達電子
- 台達電
- 臺達電
summary: 台達電在產業鏈中負責伺服器電源與供電架構。
legacy-keys:
- 2308.TW
listings:
- ticker: 2308.TW
  market: TW
  exchange: XTAI
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-power
  description: 伺服器電源與供電架構
  tier: 1
  baseline-path: ai-server/power.md
claims:
- id: delta-33kw-shelf-delivery
  statement: 台達提供可配置熱插拔電源單元的機架電源架。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: ocp-delta-18kw-power-shelf
    url: https://www.opencompute.org/marketplace/facilities-physical-infrastructure/delta-18kw-1ou-open-rack-v3-power-shelf/
    locator: Product Details
    read-scope: 18 kW 48／50 VDC 規格。
    stance: supporting
    applicable-period: OCP 產品頁
  - source-id: delta-33kw-power-shelf
    url: https://www.deltaww.com/en-US/products/power-solutions
    locator: Power Shelf
    read-scope: 33 kW／5+1 及熱插拔。
    stance: supporting
    applicable-period: OCP Summit 相關產品資料
- id: delta-rbc-board-module-delivery
  statement: 台達提供由中間匯流排電壓轉為板端電壓的電源模組。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: delta-rbc-ubc-ai-converters
    url: https://brandnews.deltaww.com/en/BrandCircleDetail/12476
    locator: RBC Series
    read-scope: 核對輸入輸出及位置。
    stance: supporting
    applicable-period: 2023-10
- id: delta-vilink-rpdu-delivery
  statement: 台達提供可透過 Ethernet 監測輸入與分路的機架式配電單元。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: delta-vilink-rpdu-manual
    url: https://filecenter.deltaww.com/rPDU_Selector/Files/Manual-1-PDUA117BSA23500.pdf
    locator: §2.1 General Overview
    read-scope: 查安裝位置、單／三相輸入和監控內容。
    stance: supporting
    applicable-period: ViLink Metered 手冊
- id: modulon-dph-ups-delivery
  statement: 台達提供具備可熱插拔關鍵模組的三相不斷電系統。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: delta-modulon-dph-ups
    url: https://filecenter.deltaww.com/Products/download/07/070103/Catalogue/Leaflet_UPS_DPH-300-500-600kVA_en_v3.2.pdf
    locator: Features／Technical Specifications
    read-scope: 查 DPH 輸出額定、可熱插拔模組和 normal／ECO 分列。
    stance: supporting
    applicable-period: v3.2
gaps: []
---

## 供應角色

伺服器電源與供電架構。

已核對的產品類別包括[電源供應器與電源架](/next?focus=product-power-shelf-psu)、[設施不斷電系統（UPS）](/next?focus=product-facility-ups)、[機櫃配電單元（rPDU）](/next?focus=product-rack-pdu)、[高密度電源模組](/next?focus=product-power-module)。

## 商業模式

以電力電子技術提供電源設備與系統整合方案。
