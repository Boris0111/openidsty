---
schema-version: research-v1
entity-id: company-googl
kind: company
name-zh: 谷歌
aliases:
- Google
- Alphabet
summary: 谷歌在運算晶片、資料中心與雲端業者環節的角色包括自研 TPU、超大規模雲端業者。
legacy-keys:
- GOOGL
listings:
- ticker: GOOGL
  market: US
  exchange: UNKNOWN
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers:
- provider: sec-cik
  value: '1652044'
reviewed: null
roles:
- segment-id: segment-compute
  description: 自研 TPU
  tier: 1
  baseline-path: ai-server/compute.md
- segment-id: segment-datacenter
  description: 超大規模雲端業者
  tier: 1
  baseline-path: ai-server/datacenter.md
claims: []
gaps:
- status: not-researched
  reason: 尚待核對「自研 TPU、超大規模雲端業者」對應的產品類別及官方產品文件。
---

## 供應角色

- 運算晶片：自研 TPU。
- 資料中心與雲端業者：超大規模雲端業者。
