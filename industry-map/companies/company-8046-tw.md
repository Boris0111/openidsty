---
schema-version: research-v1
entity-id: company-8046-tw
kind: company
name-zh: 南電
aliases:
- 南亞電路板
- Nan Ya PCB
summary: 南電在產業鏈中負責ABF 載板。
legacy-keys:
- 8046.TW
listings:
- ticker: 8046.TW
  market: TW
  exchange: XTAI
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-substrate
  description: ABF 載板
  tier: 1
  baseline-path: ai-server/substrate.md
claims:
- id: nan-ya-pcb-abf-and-spec-roadmap
  statement: 南電供應 ABF 載板、PP 載板與 PCB。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: nan-ya-pcb-company-8046
    url: https://www.nanyapcb.com.tw/nypcb/english/AboutNanYaPCB/CompanyProfile/Company
    locator: Major Business Lines
    read-scope: 核對公司主體、產品族。
    stance: supporting
    applicable-period: 公司簡介查核日
  - source-id: nan-ya-pcb-abf-technology-roadmap
    url: https://www.nanyapcb.com.tw/nypcb/english/Technology/ABFSRoadmap
    locator: Routing Density／Blind via／Green Material Set
    read-scope: 查現況與開發時間，以及所列材料名稱。
    stance: supporting
    applicable-period: ABF 路線圖查核日
  - source-id: nan-ya-pcb-2025-consolidated
    url: https://www.nanyapcb.com.tw/nypcb/images/InvestorRelations/FinancialReport/114Q4ENG%28Consolidated%29.pdf
    locator: 封面與公司沿革、附註產品及部門
    read-scope: 查 8046 及 FY2025 來源。
    stance: supporting
    applicable-period: FY2025 合併財報
gaps: []
---

## 供應角色

ABF 載板。

已核對的產品類別包括[ABF 封裝載板](/next?focus=product-abf-substrate)。

## 商業模式

製造、加工及銷售載板與印刷電路板。
