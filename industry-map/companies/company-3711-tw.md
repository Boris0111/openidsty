---
schema-version: research-v1
entity-id: company-3711-tw
kind: company
name-zh: 日月光投控
aliases:
- ASE Technology Holding
- 日月光投控
- ASE
summary: 日月光投控在產業鏈中負責委外封測與先進封裝。
legacy-keys:
- 3711.TW
listings:
- ticker: 3711.TW
  market: TW
  exchange: XTAI
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-advanced-packaging
  description: 委外封測與先進封裝
  tier: 1
  baseline-path: ai-server/advanced-packaging.md
claims:
- id: ase-tsv-and-focos-integration
  statement: 日月光投控旗下的日月光半導體提供 TSV 與 2.5D／3D 封裝整合。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: ase-silicon-interposer-2p5d
    url: https://ase.aseglobal.com/3d-ic-packaging/
    locator: What is 2.5D & 3D、Benefits
    read-scope: 查 TSV、HBM 及品牌的歷史量產陳述。
    stance: supporting
    applicable-period: 查核日產品頁
  - source-id: ase-focos-test-vehicles
    url: https://ase.aseglobal.com/focos/
    locator: FOCoS-CL／Bridge
    read-scope: 查示範件及 RDL/Si bridge 路徑。
    stance: supporting
    applicable-period: 產品頁示範件
  - source-id: ase-kh-parent-legal
    url: https://ase.aseglobal.com/About%20ASE/Financials/
    locator: ASE financials entity
    read-scope: 查 ASE Inc. 與上市控股關係。
    stance: supporting
    applicable-period: 查核日
- id: ase-kaohsiung-fc-assembly-delivery
  statement: 日月光高雄廠的覆晶封裝服務包含載板、重佈線層及矽中介層上的晶片整合。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: ase-kaohsiung-flip-chip
    url: https://asekh.aseglobal.com/products-services/flip-chip.html
    locator: Flip Chip Package Offerings
    read-scope: 查各種覆晶組裝的交付落點。
    stance: supporting
    applicable-period: 查核日 ASE 高雄型錄
  - source-id: ase-kh-parent-legal
    url: https://ase.aseglobal.com/About%20ASE/Financials/
    locator: ASE financials entity
    read-scope: 核對法律主體。
    stance: supporting
    applicable-period: 查核日
- id: revenue-mix
  statement: 日月光投控提供 IC 封裝與測試服務。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-10-18'
  evidence:
  - source-id: ase-20f-2025
    url: https://www.sec.gov/Archives/edgar/data/1122411/000119312526135585/d50802d20f.htm
    locator: 20-F Item 5. Operating Results（Operating Revenues）；Item 3 原料段落（EMS 比重）
    read-scope: 已讀營收段落
    stance: supporting
    applicable-period: 2024–2025
gaps: []
---

## 供應角色

委外封測與先進封裝。

已核對的產品類別包括[覆晶與委外封裝服務](/next?focus=product-flip-chip-package-service)、[晶片測試服務](/next?focus=product-chip-test-service)、[2.5D 中介層封裝](/next?focus=product-2p5d-interposer-package)。

## 商業模式

透過集團營運公司承接委外封裝與測試。
