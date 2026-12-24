---
schema-version: research-v1
entity-id: product-cloud-in-house-accelerator
kind: product
name-zh: 雲端自研加速器
aliases:
- TPU class accelerator
summary: 雲端業者自用的 AI 加速器類別。
reviewed: '2026-10-18'
definition: 雲端業者自有架構、用於自家服務的加速器。
purpose: 降低對單一商用平台的依賴並優化自有工作負載。
boundary: 對外租用的雲端算力與晶片銷售是不同收入。
adoption-conditions:
- 自有軟體堆疊成熟
bottlenecks:
- 設計夥伴與製造產能
substitution-limits:
- 自研晶片部署比例不能由產品發表推估
atlas:
  name-en: Cloud in-house accelerator
  plain: 雲端公司為自己的工作量身打造的 AI 晶片。它不求什麼都能算，只求把自家最常做的計算做得更省電、更便宜。
  why: 雲端公司用量夠大，自己設計晶片可以分散對單一供應商的依賴，也多了談價格的籌碼。這些晶片多半放在自家雲端裡使用或出租，因此帶動的是設計服務、晶圓代工、封裝與記憶體的訂單，不一定看得到對應的晶片銷售數字。
  watch:
  - 自家服務與外部客戶採用自研晶片的範圍
  - 新一代晶片的設計與量產時程
  - 合作設計公司的分工變化
  - 開發軟體的成熟度
listed-companies:
- company: company-googl
  role: TPU
  source:
    source-id: google-ironwood-tpu
    url: https://cloud.google.com/blog/products/compute/ironwood-tpus-and-new-axion-based-vms-for-your-ai-workloads
    checked: '2026-12-24'
- company: company-amzn
  role: Trainium
  source:
    source-id: aws-project-rainier
    url: https://www.aboutamazon.com/news/aws/aws-project-rainier-ai-trainium-chips-compute-cluster
    checked: '2026-12-24'
- company: company-msft
  role: Maia
  source:
    source-id: microsoft-maia-200
    url: https://blogs.microsoft.com/blog/2026/01/26/maia-200-the-ai-accelerator-built-for-inference/
    checked: '2026-12-24'
- company: company-meta
  role: MTIA
  source:
    source-id: meta-mtia-next-generation
    url: https://ai.meta.com/blog/next-generation-meta-training-inference-accelerator-AI-MTIA/
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

雲端業者自有架構、用於自家服務的加速器。降低對單一商用平台的依賴並優化自有工作負載。

## 採用條件與限制

對外租用的雲端算力與晶片銷售是不同收入。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[雲端業者自研加速器](/next?focus=role-in-house-accelerator)。公司與各自的角色見本頁的「代表公司」。
