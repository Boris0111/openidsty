---
schema-version: research-v1
entity-id: product-server-slide-rail
kind: product
name-zh: 伺服器滑軌
aliases:
- slide rail
- rail kit
- 導軌
summary: 讓伺服器在機櫃中抽換的機構件。
reviewed: '2026-10-18'
definition: 承重並讓伺服器抽出維修的滑軌與理線機構。
purpose: 支援機櫃內安裝與維修。
boundary: 機構 rail 與供電 rail／busbar 是不同角色；廠商年報稱伺服器用為「導軌」，傢俱用「滑軌」與鉸鏈不屬本產品。
adoption-conditions:
- 承重與干涉驗證
bottlenecks:
- 承重與壽命
substitution-limits:
- 同名 rail 不能配對成供電公司
atlas:
  name-en: Server slide rail
  plain: 像抽屜滑軌，讓又重又貴的伺服器可以從機櫃裡平順拉出來維修，再推回去。
  why: AI 伺服器愈來愈重，滑軌要撐得住重量，還要在很窄的空間裡順暢開合，不能碰到線材和水管。它雖是小零件，卻得配合機櫃和機箱一起設計，規格定案後中途更換很麻煩。
  watch:
  - 新平台機箱重量與滑軌規格
  - 新機櫃標準對滑軌設計的要求
  - 通過平台認證的供應商家數
  - 專利布局與訴訟進展
listed-companies:
- company: company-2059-tw
  role: 伺服器導軌與理線機構
  source:
    source-id: kingslide-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2059&year=115&mtype=F&
    checked: '2026-10-18'
- company: company-6584-two
  role: 伺服器滑軌
  source:
    source-id: repon-server-slides
    url: https://www.repon.com.tw/
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 川湖年報支持伺服器導軌的產品定位；具體型號、平台與其他供應者尚未研究。
---

## 定義與用途

承重並讓伺服器抽出維修的滑軌與理線機構。支援機櫃內安裝與維修。

## 採用條件與限制

機構 rail 與供電 rail／busbar 是不同角色。廠商年報常把伺服器用 rail kit 稱為「導軌」，把傢俱抽屜用稱為「滑軌」；本產品只指前者。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[伺服器滑軌與理線](/next?focus=role-server-rail)。公司與各自的角色見本頁的「代表公司」。川湖的伺服器導軌能力與來源見公司概覽；具體型號與平台仍待核對。
