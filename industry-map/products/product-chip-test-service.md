---
schema-version: research-v1
entity-id: product-chip-test-service
kind: product
name-zh: 晶片測試服務
aliases:
- wafer sort
- final test
summary: 在晶圓階段與封裝後篩出不良品的服務。
reviewed: '2026-10-18'
definition: 執行晶圓測試與成品測試的委外服務。
purpose: 確保交付的晶片符合規格。
boundary: 服務與 ATE 機台、探針卡和測試座是不同收入單位。
adoption-conditions:
- 測試程式與覆蓋率驗證
bottlenecks:
- 測試時間延長與產能
substitution-limits:
- 工時增加不一定等比例增加收入
atlas:
  name-en: Chip test service
  plain: 專門幫別人考晶片的考場。設計公司不想自己買昂貴的機台，就把晶圓和封裝好的晶片送來，由測試廠挑出不良品。
  why: 壞晶片愈早挑出來，浪費的封裝成本愈少；AI 晶片的封裝很貴，先測再封更加重要。測試廠要先投資機台和廠房，再靠使用率回收，因此訂單高度集中在少數客戶時，產品換代或轉單的影響會很明顯。
  watch:
  - AI 晶片測試時間與機台使用率
  - 新廠房與機台的投資進度
  - 主要客戶轉單或自建測試產能
  - 老化測試等新增項目的需求
listed-companies:
- company: company-2449-tw
  role: 積體電路測試服務
  source:
    source-id: twse-kyec-company-2449
    url: https://www.twse.com.tw/pdf/ch/2449_ch.pdf
    checked: '2026-12-24'
- company: company-3264-two
  role: 晶圓測試
  source:
    source-id: ardentec-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3264&year=115&mtype=F&
    checked: '2026-12-24'
- company: company-3711-tw
  role: 封裝與測試服務
  source:
    source-id: ase-20f-2025
    url: https://www.sec.gov/Archives/edgar/data/1122411/000119312526135585/d50802d20f.htm
    checked: '2026-10-18'
- company: company-6239-tw
  role: 封裝與測試服務
  source:
    source-id: pti-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=6239&year=115&mtype=F&
    checked: '2026-10-19'
- company: company-amkr
  role: 封裝與測試服務
  source:
    source-id: amkr-10k-2025
    url: https://www.sec.gov/Archives/edgar/data/1047127/000104712726000014/amkr-20251231.htm
    checked: '2026-10-19'
claims: []
gaps:
- status: not-researched
  reason: 已有力成、日月光投控、艾克爾的能力連結附原文主張（見公司頁）；具體型號、平台、客戶與其他列名公司尚未研究。
---

## 定義與用途

執行晶圓測試與成品測試的委外服務。確保交付的晶片符合規格。

## 採用條件與限制

服務與 ATE 機台、探針卡和測試座是不同收入單位。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[晶圓與成品測試服務](/next?focus=role-test-service)。公司與各自的角色見本頁的「代表公司」。
