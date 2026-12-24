---
schema-version: research-v1
entity-id: product-hyperscale-ai-capacity
kind: product
name-zh: 超大規模 AI 算力容量
aliases:
- hyperscale capacity
summary: 雲端業者自用或對外提供的 AI 算力。
reviewed: '2026-10-18'
definition: 超大規模業者營運的 AI 運算容量。
purpose: 支撐雲端服務與自有模型。
boundary: 設施、設備與租賃投入分開。
adoption-conditions:
- 接電與驗收完成
bottlenecks:
- 電力與許可
substitution-limits:
- 簽約 MW 不等於已上線容量
atlas:
  name-en: Hyperscale AI capacity
  plain: 大型雲端公司自己蓋機房、裝滿 AI 伺服器，像電力公司蓋電廠一樣。這些算力一部分拿來訓練自家模型、跑自家服務，一部分租給客戶。
  why: 整條供應鏈的需求從這裡開始。雲端公司先決定蓋多少機房、買哪一種加速器，之後才輪到伺服器、記憶體、電源與散熱接單。錢花下去到算力真的能用，中間還隔著供電、機房完工與設備驗收，任何一段慢了，後面的訂單都會延後。
  watch:
  - 各家資本支出中用在伺服器與機房的比重
  - 新機房的接電與完工進度
  - 自研晶片與外購 GPU 的搭配方式
  - 已簽約的電力容量有多少真正上線
listed-companies:
- company: company-msft
  role: 雲端服務與 AI 資料中心
  source:
    source-id: microsoft-fairwater-datacenter
    url: https://blogs.microsoft.com/blog/2025/09/18/inside-the-worlds-most-powerful-ai-datacenter/
    checked: '2026-12-24'
- company: company-googl
  role: 雲端服務與自研加速器
  source:
    source-id: google-ironwood-tpu
    url: https://cloud.google.com/blog/products/compute/ironwood-tpus-and-new-axion-based-vms-for-your-ai-workloads
    checked: '2026-12-24'
- company: company-amzn
  role: 雲端服務與自研加速器叢集
  source:
    source-id: aws-project-rainier
    url: https://www.aboutamazon.com/news/aws/aws-project-rainier-ai-trainium-chips-compute-cluster
    checked: '2026-12-24'
- company: company-meta
  role: 自用 AI 運算叢集
  source:
    source-id: meta-ai-infrastructure-2025
    url: https://engineering.fb.com/2025/09/29/data-infrastructure/metas-infrastructure-evolution-and-the-advent-of-ai/
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

超大規模業者營運的 AI 運算容量。支撐雲端服務與自有模型。

## 採用條件與限制

設施、設備與租賃投入分開。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[超大規模雲端與自用運算](/next?focus=role-hyperscale-operator)。公司與各自的角色見本頁的「代表公司」。
