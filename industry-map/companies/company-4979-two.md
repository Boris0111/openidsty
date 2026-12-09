---
schema-version: research-v1
entity-id: company-4979-two
kind: company
name-zh: 華星光
aliases:
- Luxnet
- 華星光通
- 華星光通科技股份有限公司
summary: 華星光在產業鏈中負責光收發模組。
legacy-keys:
- 4979.TWO
listings:
- ticker: 4979.TWO
  market: TW
  exchange: ROCO
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-networking
  description: 光收發模組
  tier: 2
  baseline-path: ai-server/networking.md
claims:
- id: optical-engine-and-coherent-boundary
  statement: 華星光提供光引擎、相干光收發模組及光元件代工服務。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: luxnet-annual-report-2025-ir
    url: https://www.luxnetcorp.com.tw/storage/architecture/page~103/page~123/114_4.pdf
    locator: 第 72、81、83 頁（PDF 73、82、84）
    read-scope: 已讀商品表、OEM／ODM 及 800G ZR 開發列。
    stance: supporting
    applicable-period: 114 年度
- id: cw-dfb-die-delivery
  statement: 華星光年報列出供光通訊使用的連續波 DFB 雷射晶粒。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: luxnet-annual-report-2025-ir
    url: https://www.luxnetcorp.com.tw/storage/architecture/page~103/page~123/114_4.pdf
    locator: 第 72、81、83 頁（PDF 73、82、84）
    read-scope: 已讀 CW DFB 晶粒合作、採用描述與產品研發。
    stance: supporting
    applicable-period: 114 年度
  - source-id: luxnet-cwdm-milestones
    url: https://www.luxnetcorp.com.tw/about-111-page179
    locator: 民國 112、113 年沿革
    read-scope: 已讀製程開發、應用及組裝技術。
    stance: supporting
    applicable-period: 2023／2024 里程碑，2026-11-24 查閱
gaps: []
---

## 供應角色

光收發模組。

已核對的產品類別包括[光收發模組](/next?focus=product-optical-transceiver)、[磷化銦雷射晶片](/next?focus=product-inp-laser-chip)。

## 商業模式

依委託範圍提供光元件、光引擎及模組的 OEM／ODM 服務。
