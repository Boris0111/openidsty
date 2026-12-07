---
schema-version: research-v1
entity-id: company-dell
kind: company
name-zh: 戴爾
aliases: []
summary: Dell XE9712 的 GB300 NVL72 手冊列出同櫃運算托盤、NVSwitch、供電與液路的上電順序。
legacy-keys:
- DELL
listings:
- ticker: DELL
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
  description: 伺服器品牌
  tier: 2
  baseline-path: ai-server/odm.md
claims:
- id: xe9712-gb300-integration
  statement: Dell XE9712 的 GB300 NVL72 手冊列出同櫃運算托盤、NVSwitch、供電與液路的上電順序。
  confidence: well-supported
  conditions:
  - 適用該安裝與服務手冊的 XE9712 配置。
  reviewed: '2026-12-05'
  evidence:
  - source-id: dell-xe9712-rack
    url: https://www.dell.com/support/manuals/en-us/poweredge-xe9712i/xe9712i_ism/rack-power-sequence?guid=guid-fca262ad-d755-445c-9efe-28a98dab5e10&lang=en-us
    locator: Rack Power Sequence
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 查核日可取得的公開手冊
gaps:
- status: not-researched
  reason: 本批聚焦 AI 機櫃主題，其他產品線及公司層級曝險另行研究。
---

## AI 機櫃研究

Dell XE9712 的 GB300 NVL72 手冊列出同櫃運算托盤、NVSwitch、供電與液路的上電順序。

上電順序讓讀者辨認哪些場址準備屬於機櫃交付。比較時記錄客戶選用的安裝服務與供電配置。 可由[產品頁](/next?focus=product-ai-rack-system)或[專題讀表](/next?focus=research-hbm4-platform-adoption)繼續比較。

## 供應角色

- 伺服器品牌


## 研究界線

研究範圍以本文列出的平台、料號及交付為準。
