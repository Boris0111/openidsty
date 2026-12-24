---
schema-version: research-v1
entity-id: product-smart-cable-module
kind: product
name-zh: 智慧線纜模組
aliases:
- SCM
- Smart Cable Module
summary: 供線纜廠整合進主動銅線組的線端電子模組。
reviewed: '2026-11-24'
definition: 整合在線端的主動模組，依指定協議處理高速電訊號。
purpose: 讓線纜廠將主動訊號處理整合進銅線組。
boundary: 交付範圍為線端模組。完整 AEC 另含銅線、兩端接頭與整組驗證。
adoption-conditions:
- 線端模組須符合端點協議、速率與接頭規格。
bottlenecks:
- 成品可達線長及誤碼率取決於線材和整合後的通道驗證。
substitution-limits:
- Ethernet 與 PCIe／CXL 模組須分別核對協議，線端模組須經組裝才能作為完整線組使用。
atlas:
  name-en: Smart cable module
  plain: 放進線纜接頭裡的小電路板，上面有負責整理訊號的晶片。線纜廠買來裝進自己的接頭，就能做出主動式銅線。
  why: 它把晶片設計和線纜製造分開，晶片公司不必自己做線，線纜廠也不必自己開發晶片。客戶因此能找多家線纜廠供貨，但訊號品質和相容性仍要由晶片、模組和線材一起驗證。
  watch:
  - 採用模組分工或整條線組直接供應的比例
  - 合作線纜廠的數量與認證進度
  - 新一代速率模組的推出時間
  - 模組的遙測與管理功能需求
listed-companies:
- company: company-alab
  role: 智慧線纜模組
  source:
    source-id: astera-taurus-scm-brief
    url: https://www.asteralabs.com/wp-content/uploads/2025/05/PB_Taurus_Ethernet_Smart_Cable_Modules.pdf
    checked: '2026-11-24'
claims:
- id: cable-integration
  statement: Taurus SCM 供 Ethernet 銅線組整合，Aries SCM 供 PCIe／CXL 線組整合。
  confidence: well-supported
  conditions:
  - 模組與成品線組分開。Taurus 的長度與 BER 取決於整合用線材與測試結果，不能外推 Aries 的 PCIe 距離。
  reviewed: '2026-11-24'
  evidence:
  - source-id: astera-taurus-scm-brief
    url: https://www.asteralabs.com/wp-content/uploads/2025/05/PB_Taurus_Ethernet_Smart_Cable_Modules.pdf
    locator: Product Family Information、Description
    read-scope: 已讀各 800G SCM 與 3 m 30 AWG；出貨給線纜組件整合。
    stance: supporting
    applicable-period: 2026-11-24 查閱
  - source-id: alab-10k-2025
    url: https://www.sec.gov/Archives/edgar/data/1736297/000173629726000010/alab-20251231.htm
    locator: Item 1. Business：Aries／Taurus
    read-scope: 重讀 Aries PCIe/CXL 及 Taurus Ethernet 模組。
    stance: supporting
    applicable-period: FY2025 Form 10-K
gaps: []
---

## 定義與用途

智慧線纜模組位於銅線組的線端。線纜廠選擇符合端點協議的模組，再搭配線材與接頭組成可安裝的線組。[主動電纜](/next?focus=product-active-electrical-cable)頁說明整組交付與採用條件。

## 採用條件與限制

核對端點協議、每端速率與接頭，再以實際線材驗證整段通道。Taurus 產品簡介的線長範例限於該模組與參考線徑，PCIe／CXL 線組須依自己的通道條件驗證。

## 供應角色與公司

[Astera Labs](/next?focus=company-alab) 提供 Ethernet 與 PCIe／CXL 線端模組，可由[電訊號連接晶片與主動線材](/next?focus=role-electrical-connectivity)查看同一角色的其他交付類別。
