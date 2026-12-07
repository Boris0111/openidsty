---
schema-version: research-v1
entity-id: company-smci
kind: company
name-zh: 美超微
aliases: []
summary: Supermicro 的 SRS-GB300-NVL72 型錄列出 18 個運算節點、72 顆 B300 及機櫃內 CDU 配置。
legacy-keys:
- SMCI
listings:
- ticker: SMCI
  market: US
  exchange: UNKNOWN
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
research-depth: basic
reviewed: '2026-12-05'
roles:
- segment-id: segment-odm
  description: 伺服器品牌與整合
  tier: 1
  baseline-path: ai-server/odm.md
claims:
- id: gb300-rack-integration
  statement: Supermicro 的 SRS-GB300-NVL72 型錄列出 18 個運算節點、72 顆 B300 及機櫃內 CDU 配置。
  confidence: well-supported
  conditions:
  - 適用該型錄的 SRS-GB300-NVL72 配置。
  reviewed: '2026-12-05'
  evidence:
  - source-id: supermicro-srs-gb300
    url: https://www.supermicro.com/en/products/rack/srs-gb300-nvl72
    locator: Rack-Level Specifications／Rack Configuration 與 Liquid Cooling
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 查核日可取得的公開規格
gaps:
- status: not-researched
  reason: 本批聚焦 AI 機櫃主題，其他產品線及公司層級曝險另行研究。
---

## AI 機櫃研究

Supermicro 的 SRS-GB300-NVL72 型錄列出 18 個運算節點、72 顆 B300 及機櫃內 CDU 配置。

整合能力涵蓋硬體、液冷和部署服務。可用 CDU、場址接管與維修責任比較方案。 可由[產品頁](/next?focus=product-ai-rack-system)或[專題讀表](/next?focus=research-hbm4-platform-adoption)繼續比較。

## 供應角色

- 伺服器品牌與整合


## 研究界線

研究範圍以本文列出的平台、料號及交付為準。
