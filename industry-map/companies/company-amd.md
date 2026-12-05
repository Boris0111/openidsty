---
schema-version: research-v1
entity-id: company-amd
kind: company
name-zh: 超微
aliases:
- Advanced Micro Devices
summary: MI355X 為 CDNA 4 加速器，官方列出每顆 288 GB HBM3E、峰值頻寬 8 TB/s。AMD 點名 Micron 與 Samsung Electronics 為 MI350 系列的 HBM3E 來源。
legacy-keys:
- AMD
listings:
- ticker: AMD
  market: US
  exchange: UNKNOWN
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers:
- provider: sec-cik
  value: '2488'
research-depth: basic
reviewed: '2026-12-05'
roles:
- segment-id: segment-compute
  description: MI 系列 GPU
  tier: 1
  baseline-path: ai-server/compute.md
claims:
- id: mi350x-memory
  statement: MI355X 為 CDNA 4 加速器，官方列出每顆 288 GB HBM3E、峰值頻寬 8 TB/s。AMD 點名 Micron 與 Samsung Electronics 為 MI350 系列的 HBM3E 來源。
  confidence: well-supported
  conditions:
  - 峰值以 MI355X 單顆規格計，供應商名單適用 MI350 系列。
  reviewed: '2026-12-05'
  evidence:
  - source-id: amd-mi350-specifications
    url: https://www.amd.com/en/blogs/2025/amd-instinct-mi350-series-and-beyond-accelerating-the-future-of-ai-and-hpc.html
    locator: Powering Tomorrow’s AI Workloads；The Numbers That Matter
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 2025 年 MI350 系列首發資料
gaps:
- status: not-researched
  reason: 本批聚焦 AI 機櫃主題，其他產品線及公司層級曝險另行研究。
---

## AI 機櫃研究

MI355X 為 CDNA 4 加速器，官方列出每顆 288 GB HBM3E、峰值頻寬 8 TB/s。AMD 點名 Micron 與 Samsung Electronics 為 MI350 系列的 HBM3E 來源。

MI355X 另有 8 顆 GPU 的 UBB 2.0 平台。比較替代時一起看互連拓樸與 ROCm 的工作負載支援。 可由[產品頁](/next?focus=product-ai-gpu-accelerator)或[專題讀表](/next?focus=research-hbm4-platform-adoption)繼續比較。

## 供應角色

- MI 系列 GPU


## 研究界線

研究範圍以本文列出的平台、料號及交付為準。
