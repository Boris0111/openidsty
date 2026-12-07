---
schema-version: research-v1
entity-id: company-005930-ks
kind: company
name-zh: 三星電子
aliases: []
summary: Samsung Electronics 在 2026 年 2 月公告開始量產 HBM4 並向客戶出貨，12 層配置標示 24–36 GB。
legacy-keys:
- 005930.KS
listings:
- ticker: 005930.KS
  market: KR
  exchange: XKRX
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
research-depth: basic
reviewed: '2026-12-05'
roles:
- segment-id: segment-memory
  description: HBM 與 DRAM
  tier: 1
  baseline-path: ai-server/memory.md
- segment-id: segment-foundry
  description: 先進製程代工
  tier: 2
  baseline-path: semiconductor/foundry.md
claims:
- id: hbm4-commercial-shipment
  statement: Samsung Electronics 在 2026 年 2 月公告開始量產 HBM4 並向客戶出貨，12 層配置標示 24–36 GB。
  confidence: well-supported
  conditions:
  - 以公告所述商用出貨與 12 層產品規格為準。
  reviewed: '2026-12-05'
  evidence:
  - source-id: samsung-hbm4-shipment-2026
    url: https://news.samsung.com/global/samsung-ships-industry-first-commercial-hbm4-with-ultimate-performance-for-ai-computing
    locator: 開頭與 Setting the Bar for Maximum Performance and Efficiency
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 2026-02-12 公告
gaps:
- status: not-researched
  reason: 本批聚焦 AI 機櫃主題，其他產品線及公司層級曝險另行研究。
---

## AI 機櫃研究

Samsung Electronics 在 2026 年 2 月公告開始量產 HBM4 並向客戶出貨，12 層配置標示 24–36 GB。

公開規格提到 logic base die 的製程，可用於技術比較。下一階段看具名平台與較高堆疊料號的披露。 可由[產品頁](/next?focus=product-hbm-stack)或[專題讀表](/next?focus=research-hbm4-platform-adoption)繼續比較。

## 供應角色

- HBM 與 DRAM
- 先進製程代工


## 研究界線

研究範圍以本文列出的平台、料號及交付為準。
