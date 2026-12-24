---
schema-version: research-v1
entity-id: product-rack-manifold
kind: product
name-zh: 機櫃歧管
aliases:
- manifold
summary: 把冷卻液分配給各伺服器的管路。
reviewed: '2026-10-18'
definition: 機櫃內分配與匯集冷卻液的歧管。
purpose: 讓各伺服器冷板取得流量。
boundary: CDU 管理迴路與換熱，歧管負責分配。
adoption-conditions:
- 流量分布與壓降驗證
bottlenecks:
- 漏液與堵塞
substitution-limits:
- 不能以 CDU 額定容量比較歧管
atlas:
  name-en: Rack manifold
  plain: 機櫃背後的分水管。冷卻液從 CDU 進來，由歧管平均分給每一台伺服器，變熱之後再集中送回去。
  why: 每個分支的水量要夠平均，否則離得遠的伺服器會比較熱。它要接很多快接頭，焊接和清潔只要出一點問題就會漏液或堵塞，因此通常和冷板、接頭、CDU 一起做整套驗證。
  watch:
  - 新機櫃標準的歧管規格
  - 焊接與清潔度的檢驗要求
  - 整套液冷方案由同一家供應的比例
  - 安裝現場的漏液事件與改善
listed-companies:
- company: company-auras
  role: 分歧管
  source:
    source-id: auras-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3324&year=115&mtype=F&
    checked: '2026-10-18'
- company: company-avc
  role: 機架歧管
  source:
    source-id: avc-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3017&year=115&mtype=F&
    checked: '2026-10-18'
claims: []
gaps:
- status: not-researched
  reason: 已有雙鴻的能力連結附原文主張（見公司頁）；具體型號、平台、客戶與其他列名公司尚未研究。
---

## 定義與用途

機櫃內分配與匯集冷卻液的歧管。讓各伺服器冷板取得流量。

## 採用條件與限制

CDU 管理迴路與換熱，歧管負責分配。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[機櫃歧管](/next?focus=role-rack-manifold)。公司與各自的角色見本頁的「代表公司」。
