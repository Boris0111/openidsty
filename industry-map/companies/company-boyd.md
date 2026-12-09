---
schema-version: research-v1
entity-id: company-boyd
kind: company
name-zh: Boyd
aliases:
- Boyd
- Boyd Corporation
- Boyd Thermal
summary: Boyd 現以工程材料為主，原熱管理業務已於 2026 年 3 月完成移轉。
legacy-keys:
- PRIVATE:boyd
listings: []
source-identifiers: []
reviewed: '2026-10-18'
roles:
- segment-id: segment-thermal
  description: 液冷冷板
  tier: 2
  baseline-path: ai-server/thermal.md
claims:
- id: engineered-materials-lines
  statement: Boyd 的工程材料產品包括絕緣與屏蔽材料、密封件、熱介面材料及石墨散熱片。
  confidence: well-supported
  conditions:
  - 熱介面材料與石墨散熱片和已售出熱管理業務的界線，官網與新聞稿都未說明
  reviewed: '2026-10-18'
  evidence:
  - source-id: boyd-company-pages
    url: https://www.boydcorp.com/about-boyd/locations.html
    locator: https://www.boydcorp.com/engineered-materials.html「What are Engineered Materials?」與產品線清單
    read-scope: 已讀工程材料頁
    stance: supporting
    applicable-period: 2026-10-18 所讀官網
gaps: []
---

## 供應角色

液冷冷板為原熱管理業務的歷史環節角色。現行工程材料產品包括熱介面材料與石墨散熱片。
