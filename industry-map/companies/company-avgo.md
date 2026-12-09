---
schema-version: research-v1
entity-id: company-avgo
kind: company
name-zh: 博通
aliases:
- Broadcom
- Broadcom Inc.
summary: 博通的供應角色涵蓋客製 ASIC 設計與交付、交換器晶片。
legacy-keys:
- AVGO
listings:
- ticker: AVGO
  market: US
  exchange: XNAS
  share-class: common stock
  valid-from: null
  valid-to: null
source-identifiers:
- provider: sec-cik
  value: '1730168'
reviewed: '2026-11-24'
roles:
- segment-id: segment-compute
  description: 客製 ASIC 設計與交付
  tier: 1
  baseline-path: ai-server/compute.md
- segment-id: segment-networking
  description: 交換器晶片
  tier: 1
  baseline-path: ai-server/networking.md
claims:
- id: custom-silicon
  statement: 博通為客戶設計 AI、HPC、網路與儲存用 ASIC，提供設計技術與 IP 整合平台。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-10-18'
  evidence:
  - source-id: avgo-10k-fy2025
    url: https://www.sec.gov/Archives/edgar/data/1730168/000173016825000121/avgo-20251102.htm
    locator: Item 1. Business（Networking Connectivity／Custom Silicon Solutions）
    read-scope: 已讀產品說明
    stance: supporting
    applicable-period: FY2025 10-K
- id: bcm57708-host-adapter-delivery
  statement: 博通提供以 PCIe 連接主機的高速 Ethernet 網卡成品。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: broadcom-bcm57708-nic-brief
    url: https://docs.broadcom.com/doc/57708-PB
    locator: Overview、Features、Ordering Information
    read-scope: 已讀單埠 800GbE、PCIe 6 x16、RoCE、OSFP-RHS 與 PCIe／OCP 料號。
    stance: supporting
    applicable-period: 57708-PB103，2026-03-13
- id: tomahawk-asic-delivery
  statement: 博通提供供資料中心 Ethernet 交換器整合的交換 ASIC。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: broadcom-tomahawk-6-volume-2026
    url: https://investors.broadcom.com/news-releases/news-release-details/broadcom-now-shipping-worlds-first-1024-tbps-switch-production
    locator: 開頭及 Highly optimized 段
    read-scope: 已讀 Tomahawk 6 家族量產出貨。
    stance: supporting
    applicable-period: '2026-03-12'
  - source-id: accton-as9817-64o-datasheet
    url: https://www.accton.com/wp-content/uploads/2023/09/2023-036-AS9817-64O_Accton-R01-20230905-1.pdf
    locator: Key Components
    read-scope: 已讀指定整機與 BCM78900 控制器。
    stance: supporting
    applicable-period: E092023-AP-R01
- id: bcm85822-optical-dsp-delivery
  statement: 博通提供整合雷射驅動器的光模組 DSP，負責主機側與光路側之間的訊號轉換。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: broadcom-bcm85822-optical-dsp-brief
    url: https://docs.broadcom.com/doc/85822-DIE-PB
    locator: Overview、Key Features
    read-scope: 已讀 gearbox、driver 及 FEC。
    stance: supporting
    applicable-period: 85822-DIE-PB100，2023-09-18
- id: inp-laser-fabrication-scope
  statement: 博通在自有晶圓廠使用 InP 及 GaAs 製程製造光纖通訊用雷射。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: avgo-10k-fy2025
    url: https://www.sec.gov/Archives/edgar/data/1730168/000173016825000121/avgo-20251102.htm
    locator: Item 1. Business：Manufacturing
    read-scope: 重讀自有 InP／GaAs 雷射與外包 CMOS 的範圍。
    stance: supporting
    applicable-period: FY2025 截至 2025-11-02
gaps: []
---

## 供應角色

客製 ASIC 設計與交付。

交換器晶片。

已核對的產品類別包括[客製 AI ASIC](/next?focus=product-custom-ai-asic)、[交換器晶片](/next?focus=product-ethernet-switch-asic)、[磷化銦雷射晶片](/next?focus=product-inp-laser-chip)、[資料中心主機網路介面卡](/next?focus=product-datacenter-network-adapter)、[光通訊 DSP](/next?focus=product-optical-dsp)。

## 商業模式

以委外製造為主，部分專有製程由自有晶圓廠生產。
