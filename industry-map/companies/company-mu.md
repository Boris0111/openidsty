---
schema-version: research-v1
entity-id: company-mu
kind: company
name-zh: 美光
aliases:
- Micron
summary: Micron 公告首季已大量出貨為 Vera Rubin 設計的 36 GB、12 層 HBM4。同次公告另披露 48 GB、16 層 HBM4 已送樣。
legacy-keys:
- MU
listings:
- ticker: MU
  market: US
  exchange: UNKNOWN
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers:
- provider: sec-cik
  value: '723125'
research-depth: basic
reviewed: '2026-12-05'
roles:
- segment-id: segment-memory
  description: HBM 與 DRAM
  tier: 1
  baseline-path: ai-server/memory.md
claims:
- id: hbm4-shipment-stages
  statement: Micron 公告首季已大量出貨為 Vera Rubin 設計的 36 GB、12 層 HBM4。同次公告另披露 48 GB、16 層 HBM4 已送樣。
  confidence: well-supported
  conditions:
  - 以 2026-03-16 公告中的兩種產品階段為準。
  reviewed: '2026-12-05'
  evidence:
  - source-id: micron-hbm4-gtc-2026
    url: https://investors.micron.com/news/press-release/2026/Micron-in-High-Volume-Production-of-HBM4-Designed-for-NVIDIA-Vera-Rubin-PCIe-Gen6-SSD-and-SOCAMM2-03-16-2026/default.aspx
    locator: News highlights 與正文首兩段
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 2026-03-16 公告
gaps:
- status: not-researched
  reason: 本批聚焦 AI 機櫃主題，其他產品線及公司層級曝險另行研究。
---

## AI 機櫃研究

Micron 公告首季已大量出貨為 Vera Rubin 設計的 36 GB、12 層 HBM4。同次公告另披露 48 GB、16 層 HBM4 已送樣。

高堆疊料號的客戶驗證與既有料號的量產是兩條時間線。接著看 48 GB 料號何時有量產與指定平台的新公告。 可由[產品頁](/next?focus=product-hbm-stack)或[專題讀表](/next?focus=research-hbm4-platform-adoption)繼續比較。

## 供應角色

- HBM 與 DRAM


## 研究界線

研究範圍以本文列出的平台、料號及交付為準。
