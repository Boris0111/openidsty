---
schema-version: research-v1
entity-id: company-1504-tw
kind: company
name-zh: 東元電機
aliases:
- 東元
- TECO
- TECO Electric & Machinery
summary: 東元電機在產業鏈中負責供應設施變壓設備與機電工程。
legacy-keys: []
listings:
- ticker: 1504.TW
  market: TW
  exchange: XTAI
  share-class: common stock
  valid-from: null
  valid-to: null
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-datacenter
  description: 供應設施變壓設備與機電工程
  tier: 2
  baseline-path: ai-server/datacenter.md
claims:
- id: tecobar-busway-delivery
  statement: 東元集團透過 TECOBAR 提供低壓鑄樹脂銅母線。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: tecobar-lb-busway
    url: https://www.tecobar.com.tw/en/product-396369/LV-Cast-Resin-Insulated-Busway-Copper-Busway-LB-Series.html
    locator: LB Series／Technical Data
    read-scope: 查 1 kV 以下、6,300 A 規格列。
    stance: supporting
    applicable-period: 查核日 LB 系列
  - source-id: teco-2026-tecobar-affiliation
    url: https://www.teco.com.tw/en-us/press/news/TECO-Showcases-Integrated-Modular-Data-Center-Solutions-in-Singapore--Targeting-Southeast-Asia-s-AI-Infrastructure-Opportunities?tags=1014
    locator: Exhibition／its subsidiary TECOBAR
    read-scope: 確認集團歸屬及子公司展示的母線類型。
    stance: supporting
    applicable-period: 2026 年公告
- id: teco-switchgear-delivery
  statement: 東元的資料中心中低壓開關設備方案涵蓋設計、製造、安裝與維護。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: teco-datacenter-solutions
    url: https://www.teco.com.tw/en-us/solution/data-center/
    locator: MV & LV Switchgear
    read-scope: 查製造、安裝、維修與整合責任。
    stance: supporting
    applicable-period: 東元查核日解決方案頁
- id: facility-transformer-delivery
  statement: 東元提供乾式配電、油浸配電與油浸電力變壓器。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: teco-transformer-catalog
    url: https://www.teco.com.tw/en-us/products/power-transmission/transformer/
    locator: Product：三類變壓器
    read-scope: 確認乾式、油浸配電與油浸電力級的額定範圍。
    stance: supporting
    applicable-period: 查核日產品型錄
  - source-id: teco-transformer-spec-guide
    url: https://www.teco.com.tw/upload/userfiles/files/%E8%AE%8A%E5%A3%93%E5%99%A8%E5%9E%8B%E9%8C%84%E8%8B%B1%E6%96%87%E7%89%88_251210_final_TECO_Transformers.pdf
    locator: DRY CAST RESIN–DISTRIBUTION TRANSFORMER 規格表 2,500 kVA 列
    read-scope: 查一次側／二次側、空載、75°C 負載損耗及阻抗。
    stance: supporting
    applicable-period: 2025-12 型錄
  - source-id: teco-datacenter-solutions
    url: https://www.teco.com.tw/en-us/solution/data-center/
    locator: Transformer／Data Center Engineering
    read-scope: 核對出廠與型式試驗及場址工程範圍。
    stance: supporting
    applicable-period: 查核日資料中心方案
gaps: []
---

## 供應角色

供應設施變壓設備與機電工程。

已核對的產品類別包括[資料中心變壓器](/next?focus=product-datacenter-transformer)、[資料中心開關與配電盤](/next?focus=product-datacenter-switchgear)、[設施母線槽與分接盒](/next?focus=product-datacenter-busway)。

## 商業模式

製造供配電設備，並提供涵蓋機電工程的整合交付。
