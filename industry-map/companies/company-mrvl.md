---
schema-version: research-v1
entity-id: company-mrvl
kind: company
name-zh: 邁威爾
aliases:
- Marvell
- Marvell Technology
summary: 邁威爾的供應角色涵蓋客製 ASIC 設計、光通訊數位訊號處理晶片。
legacy-keys:
- MRVL
listings:
- ticker: MRVL
  market: US
  exchange: XNAS
  share-class: common stock
  valid-from: null
  valid-to: null
source-identifiers:
- provider: sec-cik
  value: '1835632'
reviewed: '2026-11-24'
roles:
- segment-id: segment-compute
  description: 客製 ASIC 設計
  tier: 1
  baseline-path: ai-server/compute.md
- segment-id: segment-networking
  description: 光通訊數位訊號處理晶片
  tier: 1
  baseline-path: ai-server/networking.md
claims:
- id: custom-asic
  statement: 邁威爾依客戶規格開發 ASIC，整合高速 SerDes、運算核心與封裝介面。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-10-18'
  evidence:
  - source-id: mrvl-10k-fy2026
    url: https://www.sec.gov/Archives/edgar/data/1835632/000183563226000011/mrvl-20260131.htm
    locator: Item 1. Business（Custom ASICs）
    read-scope: 已讀客製 ASIC 段落
    stance: supporting
    applicable-period: FY2026 10-K
- id: novaspica-dsp-delivery
  statement: 邁威爾提供光模組用 DSP，涵蓋重定時與不同通道數之間的訊號轉換。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: marvell-spica-gen2-brief
    url: https://www.marvell.com/content/dam/marvell/en/public-collateral/dsp/marvell-spica-gen2-product-brief.pdf
    locator: Features、Applications
    read-scope: 已讀 8×100G、分接及光元件。
    stance: supporting
    applicable-period: MV-CD822，2022-12
  - source-id: marvell-nova-mv-cd432-brief
    url: https://www.marvell.com/content/dam/marvell/en/public-collateral/dsp/marvell-nova-1.6t-pam4-dsp-for-optical-transceiver-applications-product-brief.pdf
    locator: Features、Description
    read-scope: 已讀 16:8、調變器 driver、FEC。
    stance: supporting
    applicable-period: MV-CD432，2023-03
- id: teralynx-10-switch-delivery
  statement: 邁威爾提供用於資料中心交換器的 Ethernet 交換 ASIC。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: marvell-teralynx-10-brief
    url: https://www.marvell.com/content/dam/marvell/en/public-collateral/switching/marvell-teralynx-10-data-center-ethernet-switch-product-brief.pdf
    locator: Overview、Block Diagram
    read-scope: 已讀轉送、lane 與埠配置。
    stance: supporting
    applicable-period: 2026-11-24 查閱
  - source-id: marvell-teralynx-10-production
    url: https://www.marvell.com/company/newsroom/marvell-teralynx-512t-ethernet-switch-enters-volume-production-for-global-ai-cloud-deployments.html
    locator: 公告開頭及 SONiC 段
    read-scope: 已讀量產、客戶部署與軟體。
    stance: supporting
    applicable-period: '2024-07-25'
- id: alaska-p-and-a-delivery
  statement: 邁威爾提供 PCIe／CXL retimer，亦提供供 Ethernet AEC 整合的線端 DSP。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: marvell-alaska-p-mv-chp10160
    url: https://www.marvell.com/content/dam/marvell/en/public-collateral/pcie-retimers/marvell-alaska-p-gen6-16l-pcie-retimer-product-brief.pdf
    locator: Overview、Key Features
    read-scope: 已讀 x16、64 GT/s、CXL 及損耗。
    stance: supporting
    applicable-period: 2024-05
  - source-id: marvell-alaska-a-mv-cha180c0c
    url: https://www.marvell.com/content/dam/marvell/en/public-collateral/phys-transceivers/marvell-alaska-a-800g-pam4-dsp-product-brief.pdf
    locator: Overview、Block Diagram
    read-scope: 已讀 8:8 與 AEC 應用。
    stance: supporting
    applicable-period: 2022-02
  - source-id: marvell-alaska-p-adoption-2025
    url: https://www.marvell.com/company/newsroom/marvell-announces-pcie-retimers-adoption-by-ai-dc-providers.html
    locator: 開頭、夥伴引言
    read-scope: 已讀系列採用與機型驗證界線。
    stance: supporting
    applicable-period: '2025-12-09'
gaps: []
---

## 供應角色

客製 ASIC 設計。

光通訊數位訊號處理晶片。

已核對的產品類別包括[客製 AI ASIC](/next?focus=product-custom-ai-asic)、[光通訊 DSP](/next?focus=product-optical-dsp)、[交換器晶片](/next?focus=product-ethernet-switch-asic)、[重定時與橋接晶片](/next?focus=product-retimer)。

## 商業模式

採 fabless 模式，提供晶片設計與配套軟體。
