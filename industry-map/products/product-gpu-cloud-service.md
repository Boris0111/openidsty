---
schema-version: research-v1
entity-id: product-gpu-cloud-service
kind: product
name-zh: GPU 雲端租用
aliases:
- GPU cloud
summary: 按需租用的 AI 算力服務。
reviewed: '2026-10-18'
definition: 以 GPU 等加速器提供的雲端算力租用服務。
purpose: 讓客戶不自建即可取得算力。
boundary: 服務收入與設備採購分開。
adoption-conditions:
- 容量上線與客戶合約
bottlenecks:
- 電力與設施
substitution-limits:
- 合約金額不等於已上線容量
atlas:
  name-en: GPU cloud service
  plain: 把裝好的 AI 伺服器按時間出租，像租車一樣。客戶不必自己買機器、找機房，開好帳號就能用 GPU 訓練或執行模型。
  why: 自建算力要先付一大筆錢，還要等機房與電力；租用把這些風險轉給業者。業者得先籌錢買機器，再靠長期合約收回來，所以客戶合約、資金成本與上線時間會一起決定它撐不撐得下去，也影響伺服器訂單的穩定度。
  watch:
  - 長期合約的客戶集中程度
  - 新機房的電力取得與上線時間
  - GPU 租金走勢與機器使用率
  - 業者的舉債條件與還款時程
listed-companies:
- company: company-orcl
  role: GPU 執行個體與叢集租用
  source:
    source-id: oracle-oci-gpu-instances
    url: https://www.oracle.com/cloud/compute/gpu/
    checked: '2026-12-24'
- company: company-crwv
  role: GPU 雲端租用
  source:
    source-id: coreweave-gpu-compute
    url: https://www.coreweave.com/products/gpu-compute
    checked: '2026-12-24'
- company: company-nbis
  role: GPU 雲端租用
  source:
    source-id: nvidia-blackwell-ultra-partners
    url: https://nvidianews.nvidia.com/news/nvidia-blackwell-ultra-ai-factory-platform-paves-way-for-age-of-ai-reasoning
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

以 GPU 等加速器提供的雲端算力租用服務。讓客戶不自建即可取得算力。

## 採用條件與限制

服務收入與設備採購分開。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[AI 雲端租用業者](/next?focus=role-ai-cloud-provider)。公司與各自的角色見本頁的「代表公司」。
