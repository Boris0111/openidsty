---
schema-version: research-v1
entity-id: company-tsmc
kind: company
name-zh: 台積電
aliases:
- TSMC
- 台灣積體電路製造
- 台積公司
- 台積電
- 臺積電
- Taiwan Semiconductor
summary: 台積電的供應角色涵蓋CoWoS 與 SoIC 先進封裝、先進製程代工主要供應者。
legacy-keys:
- 2330.TW
listings:
- ticker: 2330.TW
  market: TW
  exchange: XTAI
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-advanced-packaging
  description: CoWoS 與 SoIC 先進封裝
  tier: 1
  baseline-path: ai-server/advanced-packaging.md
- segment-id: segment-foundry
  description: 先進製程代工主要供應者
  tier: 1
  baseline-path: semiconductor/foundry.md
claims:
- id: tsmc-cowos-l-family-production
  statement: 台積電的 CoWoS 封裝平台包含矽中介層、重佈線層及局部矽互連等整合方式。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: tsmc-3dfabric-cowos
    url: https://3dfabric.tsmc.com/english/dedicatedFoundry/technology/cowos.htm
    locator: CoWoS–S/R/L
    read-scope: 查結構、整合位置和量產級距。
    stance: supporting
    applicable-period: 3DFabric 查核日
  - source-id: tsmc-2025-rd-packaging
    url: https://investor.tsmc.com/static/annualReports/2025/english/pdf/2025_tsmc_ar_e_ch5.pdf
    locator: CoWoS 研發段
    read-scope: FY2025 年報確認 3.5× 自 2024 年量產。
    stance: supporting
    applicable-period: FY2025
- id: revenue-and-nodes
  statement: 台積電年報列出七奈米及更先進製程的晶圓代工服務。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-10-18'
  evidence:
  - source-id: tsmc-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2330&year=115&mtype=F&
    locator: 114 年度年報致股東報告書（PDF 第 7 頁）
    read-scope: 已讀致股東報告書營運成果
    stance: supporting
    applicable-period: 113 至 114 年度
gaps: []
---

## 供應角色

CoWoS 與 SoIC 先進封裝。

先進製程代工主要供應者。

已核對的產品類別包括[先進邏輯晶圓](/next?focus=product-advanced-logic-wafer)、[2.5D 中介層封裝](/next?focus=product-2p5d-interposer-package)。

## 商業模式

依客戶設計提供晶圓代工服務。
