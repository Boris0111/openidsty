---
schema-version: research-v1
entity-id: company-vertiv
kind: company
name-zh: Vertiv
aliases:
- Vertiv
- Vertiv Holdings
summary: Vertiv在產業鏈中負責資料中心熱管理與冷卻液分配單元。
legacy-keys:
- VRT
listings:
- ticker: VRT
  market: US
  exchange: XNYS
  share-class: Class A common stock
  valid-from: null
  valid-to: null
source-identifiers:
- provider: sec-cik
  value: '1674101'
reviewed: '2026-11-24'
roles:
- segment-id: segment-thermal
  description: 資料中心熱管理與冷卻液分配單元
  tier: 1
  baseline-path: ai-server/thermal.md
claims:
- id: powerdirect-33kw-shelf-delivery
  statement: Vertiv 提供符合 ORv3 架構的直流機架電源架及配套電源單元。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: vertiv-powerdirect-ordering-datasheet
    url: https://www.vertiv.com/4994f8/globalassets/products/critical-power/dc-power-systems/vertiv-powerdirect-it-rack/vertiv-powerdirect-it-rack-ds-en-na.pdf
    locator: Description／Ordering Information
    read-scope: 查 50 V、33 kW、個別機型與 PSU 訂購資訊。
    stance: supporting
    applicable-period: 北美資料表
- id: powerbar-impb-delivery
  statement: Vertiv 的資料中心母線槽提供銅與鋁導體選項，額定條件依地域與配置區分。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: vertiv-powerbar-impb-datasheet
    url: https://www.vertiv.com/492f82/globalassets/shared/vertiv-powerbar-impb-data-sheet-sl-70397.pdf
    locator: p.1 Overview、Standard features
    read-scope: 查 AC、額定、可配置 tap-off box。
    stance: supporting
    applicable-period: SL-70397，北美版
- id: geist-rpdu-delivery
  statement: Vertiv 提供可切換與監測插座的機架式配電單元。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: vertiv-geist-universal-rpdu
    url: https://www.vertiv.com/globalassets/products/critical-power/power-distribution/vertiv-geist-rpdu---brochure.pdf
    locator: Universal Rack PDU Model Chart，UU30009L
    read-scope: 查接線選項、額定、分路和插座。
    stance: supporting
    applicable-period: 該型錄料號
- id: vertiv-power-rack-bbu-design
  statement: Vertiv 公開的直流機架供電設計包含電池備援單元。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: vertiv-800vdc-power-rack-2026
    url: https://www.vertiv.com/en-in/about/news-and-events/news-releases/2026/vertiv-advances-800-vdc-power-architectures-to-support-growing-ai-data-center-demands/
    locator: 800 VDC power rack
    read-scope: 查整合 BBU、設計 hold-up 時間及機架與 IT 轉換的分離。
    stance: supporting
    applicable-period: 2026 供應商公告
- id: trinergy-ups-delivery
  statement: Vertiv 的三相不斷電系統提供多種功率配置，依設施供電條件選用。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: vertiv-trinergy-ups-brochure
    url: https://www.vertiv.com/4a095b/globalassets/shared/vertiv-trinergy-ups-brochure-sl-71331.pdf
    locator: Technical Data，Active power／Output
    read-scope: 查 35°C、480 VAC 的 1,500／2,000／2,500 kW 配置。
    stance: supporting
    applicable-period: SL-71331、該機型表
- id: powerboard-switchgear-delivery
  statement: Vertiv 提供可依案場配置分隔與保護裝置的低壓開關設備。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: vertiv-powerboard-lv-switchgear
    url: https://www.vertiv.com/en-asia/products-catalog/critical-power/switchgear/vertiv-ei-low-voltage-switchgear-iec/
    locator: Overview、Features
    read-scope: 核對低壓額定電流範圍與保護繼電器、箱體。
    stance: supporting
    applicable-period: PowerBoard 低壓產品頁
- id: coolchip-l2l-capability
  statement: Vertiv 的冷卻液分配單元產品包含液對液及液對氣配置。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-10-16'
  evidence:
  - source-id: vertiv-coolchip-product-reading
    url: https://www.vertiv.com/en-us/products-catalog/thermal-management/high-density-solutions/vertiv-coolchip-cdu/
    locator: CoolChip CDU／Product Family 與 Model Specifications Overview
    read-scope: 已讀公開家族說明、型號表與功能，未讀需填表的下載文件
    stance: supporting
    applicable-period: 2026-10-16 所讀產品頁；頁面發布日未提供
gaps: []
---

## 供應角色

資料中心熱管理與冷卻液分配單元。

已核對的產品類別包括[液對液 CDU](/next?focus=product-liquid-to-liquid-cdu)、[資料中心開關與配電盤](/next?focus=product-datacenter-switchgear)、[設施不斷電系統（UPS）](/next?focus=product-facility-ups)、[機櫃電池備援單元（BBU）](/next?focus=product-rack-battery-backup)、[設施母線槽與分接盒](/next?focus=product-datacenter-busway)、[機櫃配電單元（rPDU）](/next?focus=product-rack-pdu)、[電源供應器與電源架](/next?focus=product-power-shelf-psu)。

## 商業模式

透過直銷及經銷通路交付設備、零件與服務。
