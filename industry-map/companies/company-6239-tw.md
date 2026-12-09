---
schema-version: research-v1
entity-id: company-6239-tw
kind: company
name-zh: 力成
aliases:
- Powertech Technology
- 力成科技
- PTI
summary: 力成在產業鏈中負責記憶體與邏輯封測。
legacy-keys:
- 6239.TW
listings:
- ticker: 6239.TW
  market: TW
  exchange: XTAI
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-advanced-packaging
  description: 記憶體與邏輯封測
  tier: 2
  baseline-path: ai-server/advanced-packaging.md
claims:
- id: pti-fcbga-and-memory-package
  statement: 力成提供有機載板覆晶封裝，交付範圍包括記憶體與控制器的混合封裝。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: pti-flip-chip-package-catalog
    url: https://www.pti.com.tw/en/service/packaging/flip-chips
    locator: Overview／Feature／Application
    read-scope: 查 FCBGA、FCCSP、有機載板與材料。
    stance: supporting
    applicable-period: 查核日產品頁
  - source-id: pti-flip-chip-production-scope
    url: https://www.pti.com.tw/en/tech/advancetechnologycategories/flip-chip
    locator: Advanced Flip Chip Packaging Technology
    read-scope: 查 BT、ETS、MIS 與 hybrid 在生產。
    stance: supporting
    applicable-period: 查核日技術頁
  - source-id: pti-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=6239&year=115&mtype=F&
    locator: 第 73–74 頁 研究發展成果
    read-scope: 查 85 mm FCBGA 與 HBM TSV 開發。
    stance: supporting
    applicable-period: 114 年度年報
- id: revenue-mix
  statement: 力成的委外服務包括 IC 測試、晶圓級測試及封裝。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-10-19'
  evidence:
  - source-id: pti-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=6239&year=115&mtype=F&
    locator: 114 年度年報第 68 頁（PDF 第 72 頁）營業比重；第 95 頁（PDF 第 99 頁）進銷貨集中風險
    read-scope: 已讀營業比重表與集中風險
    stance: supporting
    applicable-period: 114 年度
gaps: []
---

## 供應角色

記憶體與邏輯封測。

已核對的產品類別包括[覆晶與委外封裝服務](/next?focus=product-flip-chip-package-service)、[晶片測試服務](/next?focus=product-chip-test-service)。

## 商業模式

提供從晶圓針測、封裝到最終測試的一站式服務。
