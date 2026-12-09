---
schema-version: research-v1
entity-id: company-2421-tw
kind: company
name-zh: 建準
aliases:
- Sunon
- 建準電機
- SUNON
summary: 建準在產業鏈中負責散熱風扇。
legacy-keys:
- 2421.TW
listings:
- ticker: 2421.TW
  market: TW
  exchange: XTAI
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-10-18'
roles:
- segment-id: segment-thermal
  description: 散熱風扇
  tier: 2
  baseline-path: ai-server/thermal.md
claims:
- id: revenue-mix
  statement: 建準年報列出直流與交流散熱風扇、鼓風扇及散熱模組。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-10-18'
  evidence:
  - source-id: sunon-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2421&year=115&mtype=F&
    locator: 114 年度年報第 79 頁（PDF 第 83 頁）業務主要內容營業比重
    read-scope: 已讀營業比重表
    stance: supporting
    applicable-period: 114 年度
- id: liquid-module-products
  statement: 建準年報列出水冷板、水泵、水路分配器、快接頭與水冷熱交換機。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-10-18'
  evidence:
  - source-id: sunon-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2421&year=115&mtype=F&
    locator: 114 年度年報第 79–80 頁（PDF 第 83–84 頁）公司目前產品項目、計劃開發之新產品
    read-scope: 已讀產品項目與新產品清單
    stance: supporting
    applicable-period: 114 年度年報
- id: server-share-and-named-customers
  statement: 建準年報將伺服器散熱列為風扇應用市場。
  confidence: needs-verification
  conditions:
  - 限於年報列出的應用市場。
  reviewed: '2026-10-18'
  evidence:
  - source-id: sunon-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2421&year=115&mtype=F&
    locator: 114 年度年報第 84 頁（PDF 第 88 頁）市場佔有率
    read-scope: 已讀市場佔有率段落
    stance: supporting
    applicable-period: 114 年度年報
gaps: []
---

## 供應角色

散熱風扇。

已核對的產品類別包括[伺服器散熱風扇](/next?focus=product-server-fan)、[液冷冷板](/next?focus=product-cold-plate)。

## 商業模式

以 SUNON 品牌銷售散熱產品，也參與系統協同設計。
