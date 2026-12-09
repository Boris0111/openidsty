---
schema-version: research-v1
entity-id: company-alab
kind: company
name-zh: Astera Labs
aliases:
- Astera Labs
- Astera Labs Inc.
summary: Astera Labs在產業鏈中負責連接橋接晶片。
legacy-keys:
- ALAB
listings:
- ticker: ALAB
  market: US
  exchange: XNAS
  share-class: common stock
  valid-from: null
  valid-to: null
source-identifiers:
- provider: sec-cik
  value: '1736297'
reviewed: '2026-11-24'
roles:
- segment-id: segment-networking
  description: 連接橋接晶片
  tier: 2
  baseline-path: ai-server/networking.md
claims:
- id: aries-pt6162-compliance
  statement: Astera 的 Aries PCIe retimer 產品中有經 PCI-SIG 登錄的 PCIe 6.x 元件。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: pci-sig-retimer-integrators-2026
    url: https://pcisig.com/developers/integrators-list?field_il_comp_product_type_value=All&keys=&order=created&sort=desc
    locator: 'PCI Express 6.x Components: Retimers'
    read-scope: 已讀 CPR61664 與 PT6162 兩筆，x16 64 GT/s。
    stance: supporting
    applicable-period: 2026-07-31 登錄，2026-11-24 查閱
  - source-id: astera-aries6-compliance-announcement
    url: https://www.asteralabs.com/resources/blog/industry-leading-high-volume-scorpio-smart-fabric-switches-and-aries-smart-retimers-achieve-compliance-at-first-pci-sig-6-x-workshop/
    locator: 開頭與測試段落
    read-scope: 已讀 PCIe 6.x 工作坊及原廠批量說法。
    stance: supporting
    applicable-period: 2026-11-24 核對公司技術文章
- id: taurus-aries-cable-module-delivery
  statement: Astera Taurus SCM 供 Ethernet 線組整合，Aries SCM 供 PCIe／CXL 線組整合。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: astera-taurus-scm-brief
    url: https://www.asteralabs.com/wp-content/uploads/2025/05/PB_Taurus_Ethernet_Smart_Cable_Modules.pdf
    locator: Product Family Information、Description
    read-scope: 已讀各 800G SCM 與 3 m 30 AWG；出貨給線纜組件整合。
    stance: supporting
    applicable-period: 2026-11-24 查閱
  - source-id: alab-10k-2025
    url: https://www.sec.gov/Archives/edgar/data/1736297/000173629726000010/alab-20251231.htm
    locator: Item 1. Business：Aries／Taurus
    read-scope: 重讀 Aries PCIe/CXL 及 Taurus Ethernet 模組。
    stance: supporting
    applicable-period: FY2025 Form 10-K
- id: manufacturing-partners
  statement: Astera 採委外晶圓製造與封測。
  confidence: well-supported
  conditions:
  - 依 FY2025 年報所述的製造模式。
  reviewed: '2026-10-18'
  evidence:
  - source-id: alab-10k-2025
    url: https://www.sec.gov/Archives/edgar/data/1736297/000173629726000010/alab-20251231.htm
    locator: Item 1. Business（Manufacturing and Suppliers）
    read-scope: 已讀製造段落
    stance: supporting
    applicable-period: FY2025 10-K
gaps: []
---

## 供應角色

連接橋接晶片。

已核對的產品類別包括[重定時與橋接晶片](/next?focus=product-retimer)、[智慧線纜模組](/next?focus=product-smart-cable-module)。

## 商業模式

採 fabless 模式，交付晶片、電路板與模組，並提供診斷軟體。
