---
schema-version: research-v1
entity-id: company-3081-two
kind: company
name-zh: 聯亞
aliases:
- LandMark Optoelectronics
- 聯亞光電
- 聯亞光電工業股份有限公司
- LandMark Optoelectronics Corporation
summary: 聯亞在產業鏈中負責光通訊磷化銦晶片。
legacy-keys:
- 3081.TWO
listings:
- ticker: 3081.TWO
  market: TW
  exchange: ROCO
  share-class: unspecified
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-networking
  description: 光通訊磷化銦晶片
  tier: 2
  baseline-path: ai-server/networking.md
claims:
- id: datacenter-epiwafer-delivery
  statement: 聯亞使用 MOCVD 製作光通訊用 InP 雷射與檢光元件磊晶片，並提供選定的晶圓加工服務。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: landmark-annual-report-2025-ir
    url: https://www.lmoc.com.tw/index.php?i=1&id=390&lang=cht&option=module&task=dfile
    locator: 封面、第 69 頁（PDF 73）業務範圍與商品
    read-scope: 重讀法律主體、MOCVD、產品比重與材料。
    stance: supporting
    applicable-period: 114 年度，115-03-31 刊印
  - source-id: landmark-datacenter-epiwafer
    url: https://www.lmoc.com.tw/index.php?id=110&index=2&lang=en&option=module&task=pageinfo
    locator: Data center：DFB、VCSEL、High Power CW、GaAs PD
    read-scope: 已讀各族與光柵、p-metal、波長。
    stance: supporting
    applicable-period: 官網 2026-11-24 查閱
gaps: []
---

## 供應角色

光通訊磷化銦晶片。

已核對的產品類別包括[III-V 族光通訊磊晶片](/next?focus=product-optical-epiwafer)。

## 商業模式

依客戶提供的元件結構及規格，以 MOCVD 製程提供磊晶代工。
