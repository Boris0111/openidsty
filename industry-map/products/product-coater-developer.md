---
schema-version: research-v1
entity-id: product-coater-developer
kind: product
name-zh: 塗佈顯影設備
aliases:
- coater developer
- track
summary: 在曝光前後處理光阻的設備。
reviewed: '2026-10-18'
definition: 塗佈光阻並在曝光後顯影的設備。
purpose: 配合微影完成圖案轉移。
boundary: 與曝光機、蝕刻設備分工。
adoption-conditions:
- 與曝光機連線並驗證製程
bottlenecks:
- 產線配置
substitution-limits:
- 不能以曝光機出貨直接推估
atlas:
  name-en: Coater/developer (track)
  plain: 曝光機的搭檔。曝光前先把感光液均勻塗滿晶圓，曝光後再用藥水把圖案洗出來，像傳統底片沖洗的暗房。
  why: 塗層只要厚薄不均，或沾到一顆灰塵，圖案就會出錯。它和曝光機接在一起連續運作，速度跟不上就會拖慢整條生產線，所以曝光設備擴充時通常也要一起添購，更換廠牌則要重新調整製程。
  watch:
  - 晶圓廠擴產與曝光機裝機進度
  - EUV 用新型光阻對設備的要求
  - 乾式光阻等替代流程的採用
  - 出口管制對出貨地區的影響
listed-companies:
- company: company-8035-t
  role: 塗佈顯影設備
  source:
    source-id: tel-product-lineup
    url: https://www.tel.com/product/
    checked: '2026-12-24'
- company: company-7735-t
  role: 塗佈顯影設備
  source:
    source-id: screen-spe-products
    url: https://www.screen.co.jp/spe/en/products
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

塗佈光阻並在曝光後顯影的設備。配合微影完成圖案轉移。

## 採用條件與限制

與曝光機、蝕刻設備分工。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[塗佈與顯影](/next?focus=role-lithography-track)。公司與各自的角色見本頁的「代表公司」。
