---
schema-version: research-v1
entity-id: company-crdo
kind: company
name-zh: Credo
aliases:
- Credo
- Credo Technology Group
summary: Credo在產業鏈中負責高速連接晶片與線材。
legacy-keys:
- CRDO
listings:
- ticker: CRDO
  market: US
  exchange: XNAS
  share-class: ordinary shares
  valid-from: null
  valid-to: null
source-identifiers:
- provider: sec-cik
  value: '1807794'
reviewed: '2026-11-24'
roles:
- segment-id: segment-networking
  description: 高速連接晶片與線材
  tier: 2
  baseline-path: ai-server/networking.md
claims:
- id: toucan-cpr61664-compliance
  statement: Credo 提供 PCIe／CXL retimer，其中 PCIe 6.x 元件已列入 PCI-SIG 名單。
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
- id: span-shift-aec-delivery
  statement: Credo 供應 Ethernet 主動銅纜成品，包括直連及分接線組。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: credo-800g-span-osfp-brief
    url: https://credosemi.com/wp-content/uploads/2024/10/Credo-HiWire-SPAN-AEC-800G-CAC8XXXX1A1B-C1-Product-Brief.pdf
    locator: Key Features、Product Selections
    read-scope: 已讀 8×106.25 Gb/s、OSFP-RHS 與長度。
    stance: supporting
    applicable-period: REV 100924
  - source-id: credo-800g-shift-dd-breakout-brief
    url: https://credosemi.com/wp-content/uploads/Credo_AEC_800G_SHIFT_DD-2xDD_Product_Brief_2025Sept26.pdf
    locator: Key Features、Product Selections
    read-scope: 已讀 800G 分接 2×400G 的線速與長度。
    stance: supporting
    applicable-period: 2025-09
- id: dove-80x-optical-dsp-delivery
  statement: Credo 提供光模組 DSP，依產品組態整合光元件驅動器。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: credo-dove-800-product
    url: https://credosemi.com/products/optical-dsp/dove-800/
    locator: 產品說明、規格表
    read-scope: 已讀 8:8 與各料號 driver。
    stance: supporting
    applicable-period: 2026-11-24 查閱
- id: zeroflap-800g-module-delivery
  statement: Credo 提供平行單模光纖介面的 Ethernet 可插拔光模組成品。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: credo-800g-2xdr4-osfp-rhs
    url: https://credosemi.com/products/zeroflap-optical-transceivers/800g-2xdr4-zeroflap-transceiver-osfp-rhs/
    locator: 產品說明與規格
    read-scope: 已讀 OSFP-RHS、2×DR4、光路與監控。
    stance: supporting
    applicable-period: 2026-11-24 查閱
  - source-id: credo-800g-zeroflap-ga
    url: https://s205.q4cdn.com/511065572/files/doc_news/Credo-Launches-800G-ZeroFlap-Optical-Transceivers-Engineered-for-AI-Networks-2026.pdf
    locator: 公告開頭與 News Highlights
    read-scope: 已讀 GA 範圍及 PILOT 使用。
    stance: supporting
    applicable-period: '2026-03-17'
gaps: []
---

## 供應角色

高速連接晶片與線材。

已核對的產品類別包括[主動電纜](/next?focus=product-active-electrical-cable)、[重定時與橋接晶片](/next?focus=product-retimer)、[光通訊 DSP](/next?focus=product-optical-dsp)、[光收發模組](/next?focus=product-optical-transceiver)。

## 商業模式

採 fabless 模式，線組由製造夥伴依設計整合。
