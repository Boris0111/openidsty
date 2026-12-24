---
schema-version: research-v1
entity-id: product-custom-ai-asic
kind: product
name-zh: 客製 AI ASIC
aliases:
- custom AI ASIC
summary: 依特定客戶架構設計的 AI 晶片。
reviewed: '2026-10-18'
definition: 為單一客戶工作負載客製的加速晶片。
purpose: 讓雲端業者以自有架構取得算力。
boundary: 設計服務、IP、晶圓與封裝是不同供應角色。
adoption-conditions:
- 客戶完成架構與軟體堆疊
- 製程、封裝與 HBM 方案可量產
bottlenecks:
- 設計成本攤提與量產規模
substitution-limits:
- 不能由單一工作負載名稱斷言勝過 GPU
atlas:
  name-en: Custom AI ASIC
  plain: 為單一客戶量身設計的 AI 晶片。客戶提出想要的架構，設計公司負責把它變成能生產的晶片，並協調代工、封裝和測試。
  why: 通用 GPU 什麼都能做，但也帶著用不到的功能；工作內容固定時，客製晶片可能更省電。前期設計費很高，要有足夠的用量才划算，所以訂單容易集中在少數大客戶，一個專案延後或換合作夥伴，對設計公司的影響就很大。
  watch:
  - 主要專案從設計定案到量產的時間
  - 客戶改為自己設計或增加第二家夥伴
  - 先進製程與封裝產能的取得
  - 設計收入與量產收入的比例
listed-companies:
- company: company-avgo
  role: 客製加速器設計與交付
  source:
    source-id: avgo-10k-fy2025
    url: https://www.sec.gov/Archives/edgar/data/1730168/000173016825000121/avgo-20251102.htm
    checked: '2026-10-18'
- company: company-mrvl
  role: 客製晶片設計與交付
  source:
    source-id: mrvl-10k-fy2026
    url: https://www.sec.gov/Archives/edgar/data/1835632/000183563226000011/mrvl-20260131.htm
    checked: '2026-10-18'
- company: company-2454-tw
  role: 資料中心客製 ASIC
  source:
    source-id: mediatek-datacenter-asic
    url: https://www.mediatek.com/products/data-center
    checked: '2026-12-24'
- company: company-3661-tw
  role: ASIC 設計服務
  source:
    source-id: twse-alchip-company-3661
    url: https://www.twse.com.tw/pdf/ch/3661_ch.pdf
    checked: '2026-12-24'
- company: company-3443-tw
  role: ASIC 設計與量產服務
  source:
    source-id: guc-asic-services
    url: https://www.guc-asic.com/
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 已有博通、邁威爾的能力連結附原文主張（見公司頁）；具體型號、平台、客戶與其他列名公司尚未研究。
---

## 定義與用途

為單一客戶工作負載客製的加速晶片。讓雲端業者以自有架構取得算力。

## 採用條件與限制

設計服務、IP、晶圓與封裝是不同供應角色。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[客製 ASIC 設計與交付](/next?focus=role-custom-asic-partner)。公司與各自的角色見本頁的「代表公司」。
