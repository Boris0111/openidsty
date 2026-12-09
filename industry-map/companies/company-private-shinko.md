---
schema-version: research-v1
entity-id: company-private-shinko
kind: company
name-zh: Shinko
aliases:
- 新光電氣
- 新光電氣工業
- SHINKO ELECTRIC INDUSTRIES
summary: Shinko在產業鏈中負責高階 ABF 載板。
legacy-keys:
- PRIVATE:shinko
listings: []
source-identifiers: []
reviewed: '2026-11-24'
roles:
- segment-id: segment-substrate
  description: 高階 ABF 載板
  tier: 1
  baseline-path: ai-server/substrate.md
claims:
- id: shinko-dll-and-dll3-delivery
  statement: Shinko 提供有機增層覆晶載板，包含有核心與無核心結構。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: shinko-dll-dll3-substrate
    url: https://www.shinko.co.jp/english/product/package/substrate/dll.php
    locator: Introduction／Features
    read-scope: 查 DLL、DLL3、SAP 和孔結構。
    stance: supporting
    applicable-period: 現行產品頁查核日
  - source-id: shinko-glass-core-tgv-prototype
    url: https://www.shinko.co.jp/english/news/2026/07/b2e0e1c9fadd06989a3ba3940788615cdb6ddaf4.php
    locator: ECTC 摘要
    read-scope: 查玻璃核心原型與測試。
    stance: supporting
    applicable-period: ECTC 2025 研究
  - source-id: shinko-iatf-substrate-certification
    url: https://www.shinko.co.jp/english/news/docs/20250716-01_en.pdf
    locator: Scope of certification
    read-scope: 核對 IATF 適用範圍。
    stance: supporting
    applicable-period: '2025-07-16'
gaps: []
---

## 供應角色

高階 ABF 載板。

已核對的產品類別包括[ABF 封裝載板](/next?focus=product-abf-substrate)。

## 商業模式

提供載板設計、製造及 IC 組裝支援。
