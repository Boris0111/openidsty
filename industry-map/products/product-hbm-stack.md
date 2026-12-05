---
schema-version: research-v1
entity-id: product-hbm-stack
kind: product
name-zh: HBM 高頻寬記憶體
aliases:
- HBM
- HBM4
summary: HBM 把近端高頻寬記憶體放在 GPU 旁。比較時分清世代、單堆疊容量、平台驗證與出貨。
reviewed: '2026-12-05'
definition: 多層 DRAM die 堆疊並連接邏輯 base die 的記憶體。
purpose: 提供加速器所需的記憶體頻寬與容量。
boundary: DRAM stack、base die 製程與 CoWoS 類封裝是不同分工；同環節公司不一定都是 HBM4 供應商。
adoption-conditions:
- 同一供應商的不同料號可同時處於量產及驗證。GPU 合計容量與單堆疊容量必須分開閱讀。
bottlenecks:
- 堆疊與鍵合良率
- 封裝配合與測試
substitution-limits:
- HBM 與伺服器 DRAM、NAND 不能直接互替
claims:
- id: hbm4-shipment-stages
  statement: Micron 公告首季已大量出貨為 Vera Rubin 設計的 36 GB、12 層 HBM4。同次公告另披露 48 GB、16 層 HBM4 已送樣。
  confidence: well-supported
  conditions:
  - 以 2026-03-16 公告中的兩種產品階段為準。
  reviewed: '2026-12-05'
  evidence:
  - source-id: micron-hbm4-gtc-2026
    url: https://investors.micron.com/news/press-release/2026/Micron-in-High-Volume-Production-of-HBM4-Designed-for-NVIDIA-Vera-Rubin-PCIe-Gen6-SSD-and-SOCAMM2-03-16-2026/default.aspx
    locator: News highlights 與正文首兩段
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 2026-03-16 公告
- id: hbm4-volume-shipment
  statement: SK hynix 在 2026 年第二季業績公告表示 HBM4 當季開始大量出貨。
  confidence: well-supported
  conditions:
  - 已披露的出貨是產品線口徑。
  reviewed: '2026-12-05'
  evidence:
  - source-id: sk-hynix-earnings-research
    url: https://news.skhynix.com/en/q2-2026-business-results/
    locator: 正文 HBM4 出貨段
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 2026 年第二季實績
- id: hbm4-commercial-shipment
  statement: Samsung Electronics 在 2026 年 2 月公告開始量產 HBM4 並向客戶出貨，12 層配置標示 24–36 GB。
  confidence: well-supported
  conditions:
  - 以公告所述商用出貨與 12 層產品規格為準。
  reviewed: '2026-12-05'
  evidence:
  - source-id: samsung-hbm4-shipment-2026
    url: https://news.samsung.com/global/samsung-ships-industry-first-commercial-hbm4-with-ultimate-performance-for-ai-computing
    locator: 開頭與 Setting the Bar for Maximum Performance and Efficiency
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 2026-02-12 公告
gaps: []
---

## 定義與用途

HBM 把近端高頻寬記憶體放在 GPU 旁。比較時分清世代、單堆疊容量、平台驗證與出貨。

## 採用條件與限制

同一供應商的不同料號可同時處於量產及驗證。GPU 合計容量與單堆疊容量必須分開閱讀。

## 供應角色與公司

[美光](/next?focus=company-mu)、[SK 海力士](/next?focus=company-000660-ks)、[三星電子](/next?focus=company-005930-ks)。可讀[平台換代專題](/next?focus=research-hbm4-platform-adoption)比較對應型號與出貨階段。
