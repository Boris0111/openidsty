---
schema-version: research-v1
entity-id: product-ai-rack-system
kind: product
name-zh: AI 伺服器與整櫃
aliases:
- AI rack
- AI server
summary: 整機櫃把運算、交換、配電與液路整成可部署方案。GB300 NVL72 可用來比較整櫃的交付範圍。
reviewed: '2026-12-05'
definition: 整合運算、記憶體、網路、供電與散熱的伺服器或整櫃。
purpose: 讓客戶取得可上線的算力設備。
boundary: 出廠、到貨、接電與現場驗收是不同階段。
adoption-conditions:
- 以同一機櫃型號核對電力、供水、CDU 位置與場址驗收。型錄配置代表供應能力。
bottlenecks:
- 缺料與場址條件
substitution-limits:
- 最高價晶片到貨不等於整櫃可交付
claims:
- id: gb300-rack-integration
  statement: Supermicro 的 SRS-GB300-NVL72 型錄列出 18 個運算節點、72 顆 B300 及機櫃內 CDU 配置。
  confidence: well-supported
  conditions:
  - 適用該型錄的 SRS-GB300-NVL72 配置。
  reviewed: '2026-12-05'
  evidence:
  - source-id: supermicro-srs-gb300
    url: https://www.supermicro.com/en/products/rack/srs-gb300-nvl72
    locator: Rack-Level Specifications／Rack Configuration 與 Liquid Cooling
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 查核日可取得的公開規格
- id: xe9712-gb300-integration
  statement: Dell XE9712 的 GB300 NVL72 手冊列出同櫃運算托盤、NVSwitch、供電與液路的上電順序。
  confidence: well-supported
  conditions:
  - 適用該安裝與服務手冊的 XE9712 配置。
  reviewed: '2026-12-05'
  evidence:
  - source-id: dell-xe9712-rack
    url: https://www.dell.com/support/manuals/en-us/poweredge-xe9712i/xe9712i_ism/rack-power-sequence?guid=guid-fca262ad-d755-445c-9efe-28a98dab5e10&lang=en-us
    locator: Rack Power Sequence
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 查核日可取得的公開手冊
- id: qct-gb300-power-demo
  statement: 光寶科與 QCT 展示在 QCT 的 GB300 NVL72 機櫃整合 33 kW power shelf。
  confidence: well-supported
  conditions:
  - 展示的機櫃與電源整合，QCT 是公告所列主體。
  reviewed: '2026-12-05'
  evidence:
  - source-id: liteon-qct-gb300-power-integration
    url: https://www.liteon.com/en/news/press-center/content/liteon-ocp-qct-2025
    locator: OCP Global Summit 展示與 QCT 整合段
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 2025 年 OCP Global Summit 展示
gaps: []
---

## 定義與用途

整機櫃把運算、交換、配電與液路整成可部署方案。GB300 NVL72 可用來比較整櫃的交付範圍。

## 採用條件與限制

以同一機櫃型號核對電力、供水、CDU 位置與場址驗收。型錄配置代表供應能力。

## 供應角色與公司

[美超微](/next?focus=company-smci)、[戴爾](/next?focus=company-dell)、[廣達](/next?focus=company-2382-tw)。可讀[平台換代專題](/next?focus=research-hbm4-platform-adoption)比較對應型號與出貨階段。
