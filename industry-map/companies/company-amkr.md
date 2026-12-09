---
schema-version: research-v1
entity-id: company-amkr
kind: company
name-zh: 艾克爾
aliases:
- Amkor Technology
- Amkor
summary: 艾克爾在產業鏈中負責委外封測。
legacy-keys:
- AMKR
listings:
- ticker: AMKR
  market: US
  exchange: XNAS
  share-class: common stock
  valid-from: null
  valid-to: null
source-identifiers:
- provider: sec-cik
  value: '1047127'
reviewed: '2026-11-24'
roles:
- segment-id: segment-advanced-packaging
  description: 委外封測
  tier: 2
  baseline-path: ai-server/advanced-packaging.md
claims:
- id: amkor-fcbga-bump-and-qualification
  statement: Amkor 提供使用有機載板的 FCBGA 封裝服務。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: amkor-fcbga-product-spec
    url: https://amkor.com/packaging/laminate/fcbga/
    locator: Technology Solutions／Features／Options
    read-scope: 查基板、尺寸、凸塊、開發及資格。
    stance: supporting
    applicable-period: FCBGA 型錄查核日
  - source-id: amkr-10k-2025
    url: https://www.sec.gov/Archives/edgar/data/1047127/000104712726000014/amkr-20251231.htm
    locator: Item 1 Advanced Products
    read-scope: 查 FCBGA／試產交付。
    stance: supporting
    applicable-period: FY2025 10-K
- id: amkor-tsv-meol-and-assembly
  statement: Amkor 提供 TSV 晶圓薄化、露孔與背面金屬化，以及使用矽中介層的封裝組裝。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-11-24'
  evidence:
  - source-id: amkor-tsv-backend
    url: https://amkor.com/technology/25d-3d-tsv/
    locator: MEOL production tooling and processes
    read-scope: 查 blind TSV 及後段邊界。
    stance: supporting
    applicable-period: 查核日平台頁
  - source-id: amkr-10k-2025
    url: https://www.sec.gov/Archives/edgar/data/1047127/000104712726000014/amkr-20251231.htm
    locator: Item 1 FCBGA Products
    read-scope: 查部分 2.5D FCBGA 服務。
    stance: supporting
    applicable-period: FY2025 10-K
- id: technology-portfolio
  statement: Amkor 的封測服務涵蓋凸塊、晶圓針測、封裝、預燒、系統級與最終測試。
  confidence: well-supported
  conditions:
  - 範圍限於下列來源列出的產品與服務。
  reviewed: '2026-10-19'
  evidence:
  - source-id: amkr-10k-2025
    url: https://www.sec.gov/Archives/edgar/data/1047127/000104712726000014/amkr-20251231.htm
    locator: Item 1. Business（Overview；Strategy；Research and Development）
    read-scope: 已讀業務與研發段落
    stance: supporting
    applicable-period: FY2025 10-K
gaps: []
---

## 供應角色

委外封測。

已核對的產品類別包括[覆晶與委外封裝服務](/next?focus=product-flip-chip-package-service)、[晶片測試服務](/next?focus=product-chip-test-service)、[2.5D 中介層封裝](/next?focus=product-2p5d-interposer-package)。

## 商業模式

承接委外封裝與測試。
