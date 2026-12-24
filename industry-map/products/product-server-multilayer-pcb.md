---
schema-version: research-v1
entity-id: product-server-multilayer-pcb
kind: product
name-zh: 伺服器多層電路板
aliases:
- server PCB
summary: 承載伺服器訊號與供電的成板。
reviewed: '2026-10-18'
definition: 高多層的伺服器與加速器系統電路板。
purpose: 連接晶片、記憶體與連接器。
boundary: 與 IC 封裝載板不同。
adoption-conditions:
- 層疊與可靠度驗證
bottlenecks:
- 良率
substitution-limits:
- 不由層數直接估收入
atlas:
  name-en: High-layer-count server PCB
  plain: 伺服器的主要電路板，像好幾層道路疊起來的立體交通網。層數愈多，愈能在有限面積裡安排訊號和電力，又不互相干擾。
  why: AI 伺服器要接的晶片和高速線路更多，板子變得更厚、更大、更難做。層數增加會拉長鑽孔、壓合和電鍍時間，良率也比較難維持，因此板廠擴產不等於合格產能立刻增加。
  watch:
  - 新平台電路板的層數與材料等級
  - 高階板良率與有效產能
  - 海外新廠的認證進度
  - 鑽孔等瓶頸製程的設備交期
listed-companies:
- company: company-2368-tw
  role: 伺服器與網通用電路板
  source:
    source-id: gce-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2368&year=115&mtype=F&
    checked: '2026-12-24'
- company: company-3044-tw
  role: 伺服器用電路板
  source:
    source-id: tripod-pcb-applications
    url: https://www.tripod-tech.com/
    checked: '2026-12-24'
- company: company-ttmi
  role: 資料中心用電路板
  source:
    source-id: ttmi-10k-2025
    url: https://www.sec.gov/Archives/edgar/data/1116942/000119312526051976/ttmi-20251229.htm
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

高多層的伺服器與加速器系統電路板。連接晶片、記憶體與連接器。

## 採用條件與限制

與 IC 封裝載板不同。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[伺服器電路板](/next?focus=role-server-pcb)。公司與各自的角色見本頁的「代表公司」。
