---
schema-version: research-v1
entity-id: company-nvda
kind: company
name-zh: 輝達
aliases:
- NVIDIA
- Nvidia
- 英偉達
summary: 輝達在產業鏈中負責GPU 與機櫃級規格定義者。
legacy-keys:
- NVDA
listings:
- ticker: NVDA
  market: US
  exchange: XNAS
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers:
- provider: sec-cik
  value: '1045810'
reviewed: '2026-11-24'
roles:
- segment-id: segment-compute
  description: GPU 與機櫃級規格定義者
  tier: 1
  baseline-path: ai-server/compute.md
claims:
- id: connectx8-host-adapter-delivery
  statement: NVIDIA 提供可接入伺服器 PCIe 插槽的主機網路介面卡，依組態支援 InfiniBand 或 Ethernet。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: nvidia-connectx8-compatible-opns
    url: https://networking-docs.nvidia.com/connectx8fwrn/40451020/firmware-compatible-products
    locator: Firmware Compatible Products：C8180 900-9X81E-00EX-ST0、-DT0
    read-scope: 已讀 800G XDR IB 或 2×400GbE、OSFP 及 PCIe 6 x16。
    stance: supporting
    applicable-period: ConnectX-8 Firmware Release Notes v40.45.1020
  - source-id: nvidia-connectx8-hardware-specs
    url: https://networking-docs.nvidia.com/connectx8hw/specifications
    locator: C8180 SuperNICs Specifications
    read-scope: 已讀外型、OSFP-RHS、PCIe 6 x16、散熱與協定。
    stance: supporting
    applicable-period: C8180，2026-11-24 查閱
  - source-id: nvidia-connectx8-system-requirements
    url: https://networking-docs.nvidia.com/connectx8hw/introduction
    locator: Socket Direct、System Requirements、Features and Benefits
    read-scope: 已讀 x16 或雙 PCIe 連接、驅動及平台散熱要求。
    stance: supporting
    applicable-period: ConnectX-8 使用手冊，2026-11-24 查閱
gaps: []
---

## 供應角色

GPU 與機櫃級規格定義者。

已核對的產品類別包括[資料中心主機網路介面卡](/next?focus=product-datacenter-network-adapter)。

## 商業模式

採 fabless 模式，網路產品以介面卡等硬體或整合於平台交付。
