---
schema-version: research-v1
entity-id: product-photoresist
kind: product
name-zh: 光阻
aliases:
- photoresist
summary: 曝光後形成圖案的感光材料。
reviewed: '2026-10-18'
definition: 塗佈在晶圓上、經曝光顯影形成圖案的材料。
purpose: 配合微影完成圖案轉移。
boundary: 與設備及其他材料分開。
adoption-conditions:
- 製程資格認證
bottlenecks:
- 批次穩定性
substitution-limits:
- 換料需重新認證
atlas:
  name-en: Photoresist
  plain: 塗在晶圓上的感光液，像底片的感光層。照到光的地方性質會改變，再用藥水沖洗，就留下電路圖案。
  why: 不同波長的曝光機要用不同配方，愈先進的製程對純度和感光度要求愈高。光阻要和曝光機、蝕刻條件一起調校，換一種材料就得重新驗證良率；它又有保存期限，不能大量囤貨，供應中斷會很快影響生產。
  watch:
  - EUV 用新型光阻的導入
  - 乾式光阻對傳統塗佈方式的影響
  - 材料商擴產與在地供應
  - 出口限制與供應集中風險
listed-companies:
- company: company-4186-t
  role: 半導體光阻
  source:
    source-id: tok-photoresist-products
    url: https://www.tok.co.jp/eng/products/semiconductor-pre
    checked: '2026-12-24'
- company: company-jsr
  role: 半導體光阻
  source:
    source-id: jsr-electronic-materials
    url: https://www.jsr.co.jp/jsr_e/products/em/
    checked: '2026-12-24'
- company: company-4063-t
  role: 半導體光阻
  source:
    source-id: shinetsu-electronics-materials
    url: https://www.shinetsu.co.jp/en/products/electronics-materials/
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

塗佈在晶圓上、經曝光顯影形成圖案的材料。配合微影完成圖案轉移。

## 採用條件與限制

與設備及其他材料分開。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[光阻材料](/next?focus=role-photoresist)。公司與各自的角色見本頁的「代表公司」。
