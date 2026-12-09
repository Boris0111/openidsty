---
schema-version: research-v1
entity-id: company-auras
kind: company
name-zh: 雙鴻
aliases:
- Auras
- 雙鴻科技
- AURAS Technology
summary: 雙鴻在產業鏈中負責液冷冷板、歧管與冷卻液分配單元。
legacy-keys:
- 3324.TW
listings:
- ticker: 3324.TW
  market: TW
  exchange: ROCO
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-10-18'
roles:
- segment-id: segment-thermal
  description: 液冷冷板、歧管與冷卻液分配單元
  tier: 1
  baseline-path: ai-server/thermal.md
claims:
- id: cold-plate-portfolio
  statement: 雙鴻的展會資料列出冷板、歧管與 CDU，並介紹直接液冷的客製化設計。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-10-16'
  evidence:
  - source-id: auras-ocp-2025-reading
    url: https://www.auras.com.tw/News/NewsContent/14-10/en
    locator: OCP Global Summit 2025／液冷產品及直接液冷段落
    read-scope: 以瀏覽器讀取公開新聞內文，非僅 HTTP 200 的 JavaScript 外殼
    stance: supporting
    applicable-period: 2025-10-15 展會新聞；不是 2026 出貨資料
- id: liquid-cooling-system-scope
  statement: 雙鴻年報列出分歧管、水對水及水對氣冷卻液分配裝置，以及處理器與記憶體用冷板。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-10-18'
  evidence:
  - source-id: auras-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3324&year=115&mtype=F&
    locator: 114 年度年報第 66 頁（PDF 第 70 頁）「在液冷系統解決方案中」；第 69 頁（PDF 第 73 頁）「在直接式液冷方面」
    read-scope: 已讀產業上中下游與液冷方案段落
    stance: supporting
    applicable-period: 114 年度年報（2026-04-30 上傳）
gaps: []
---

## 供應角色

液冷冷板、歧管與冷卻液分配單元。

已核對的產品類別包括[液冷冷板](/next?focus=product-cold-plate)、[機櫃歧管](/next?focus=product-rack-manifold)、[液對液 CDU](/next?focus=product-liquid-to-liquid-cdu)。

## 商業模式

由母公司接單並銷售製成品，透過集團生產據點製造。
