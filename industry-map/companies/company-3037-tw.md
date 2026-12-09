---
schema-version: research-v1
entity-id: company-3037-tw
kind: company
name-zh: 欣興
aliases:
- 欣興電子
- Unimicron
summary: 欣興在產業鏈中負責ABF 載板。
legacy-keys:
- 3037.TW
listings:
- ticker: 3037.TW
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
- id: unimicron-substrate-capability
  statement: 欣興的產品包括 IC 載板與 PCB，集團製程資料另列伺服器用 FCBGA。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: twse-unimicron-company-3037
    url: https://wwwc.twse.com.tw/pdf/en/3037_en.pdf
    locator: Company Information
    read-scope: 查股票代碼及公司主要產品。
    stance: supporting
    applicable-period: TWSE 公司資訊
  - source-id: unimicron-fy2025-mops-report
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3037&year=115&mtype=F&
    locator: 封面／營運概況
    read-scope: 核對 IC Carrier、PCB 與主要金額口徑。
    stance: supporting
    applicable-period: 114 年股東會年報
  - source-id: unimicron-hkex-subsidiary-substrate-draft
    url: https://www1.hkexnews.hk/app/sehk/2026/108620/a133776/sehk26060800915_c.pdf
    locator: 歷史、發展及公司架構
    read-scope: 查 FCBGA 工藝及集團法體；僅草稿資料。
    stance: supporting
    applicable-period: 2026-06 申請資料
  - source-id: nvidia-oct2026-substrate-capacity
    url: https://nvidianews.nvidia.com/news/nvidia-and-supply-chain-partners-expand-capacity-to-accelerate-ai-infrastructure-buildout
    locator: Increasing Substrate Capacity
    read-scope: 查欣興 KF、產能預留及目標時間。
    stance: supporting
    applicable-period: '2026-10-21'
gaps: []
---

## 供應角色

ABF 載板。

已核對的產品類別包括[ABF 封裝載板](/next?focus=product-abf-substrate)。

## 商業模式

製造與銷售 IC 載板及印刷電路板。
