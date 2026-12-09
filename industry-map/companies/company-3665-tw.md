---
schema-version: research-v1
entity-id: company-3665-tw
kind: company
name-zh: 貿聯
aliases:
- BizLink
- 貿聯-KY
- 貿聯
summary: 貿聯在產業鏈中負責高速線材與線束。
legacy-keys:
- 3665.TW
listings:
- ticker: 3665.TW
  market: TW
  exchange: XTAI
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-interconnect
  description: 高速線材與線束
  tier: 1
  baseline-path: ai-server/interconnect.md
claims:
- id: product-mix
  statement: 貿聯提供資料中心與伺服器用內部高速線組，包括 SlimSAS、Mini-SAS HD 及 OCuLink。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-12-08'
  evidence:
  - source-id: bizlink-datacenter-internal-cables
    url: https://www.bizlinktech.com/products/data-center-internal-cables
    locator: Data Center Internal Cables／Product Features
    read-scope: 已讀產品類別及內部互連用途
    applicable-period: 2026-12-08 查閱
    stance: supporting
- id: xfs-optical-assembly-capability
  statement: 貿聯集團的光纖線組包含 MPO／MTP 組件、光跳線與多芯光纜。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: bizlink-xfs-optical-acquisition
    url: https://www.bizlinktech.com/news/bizlink-completes-acquisition-of-xfs-communications-inc-advancing-optical-interconnect-leadership-for-ai-and-data-center-applications
    locator: 公告開頭與 XFS 產品段落
    read-scope: 已讀 3665、收購主體和 XFS 的跳線及高密度組件範圍。
    stance: supporting
    applicable-period: 2026-01-05，收購完成公告
  - source-id: bizlink-mpo-assemblies
    url: https://www.bizlinktech.com/product-categories/mpo-connectors
    locator: All Products
    read-scope: 已讀 MPO／APC Optical Cable 和 PPB Connector 名稱。
    stance: supporting
    applicable-period: 2026-11-24 查閱
gaps: []
---

## 供應角色

高速線材與線束。

已核對的產品類別包括[高速線材與線束](/next?focus=product-cable-assembly)、[資料中心光纖連接組件](/next?focus=product-fiber-cable-assembly)。

## 商業模式

以線組的模組化設計與打樣支援客製互連方案。
