---
schema-version: research-v1
entity-id: product-high-speed-ccl
kind: product
name-zh: 高速銅箔基板
aliases:
- CCL
- low loss laminate
summary: 製作電路板的低損耗板材。
reviewed: '2026-10-18'
definition: 銅箔與樹脂複合的高速低損耗板材。
purpose: 承載高速訊號的電路板材料。
boundary: CCL 是板材，PCB 是成板。
adoption-conditions:
- 層疊、阻抗與損耗驗證
bottlenecks:
- 材料認證
substitution-limits:
- flyover 線纜或光互連可能改變走線，但不能推定板材被替代
atlas:
  name-en: High-speed copper-clad laminate (CCL)
  plain: 電路板的原料板。把玻璃布浸上樹脂，兩面壓上銅箔，就成了一張基板；電路板廠再在上面蝕刻出線路。高速版本用特別的樹脂與玻璃布，讓訊號跑得遠又不容易變弱。
  why: 傳輸速度每提高一級，板材就要換成更低損耗的等級，否則訊號會失真。材料要先通過板廠和終端客戶認證才能用，換料等於重新驗證，所以認證時程會影響供應商能不能趕上新平台。上游的玻璃布和銅箔缺貨時，也會直接卡住基板供應。
  watch:
  - 新平台採用的板材損耗等級
  - 低介電玻璃布與高階銅箔的供給
  - 材料漲價能不能轉嫁給板廠
  - 新產線通過認證的進度
listed-companies:
- company: company-2383-tw
  role: 伺服器與網通用高速板材
  source:
    source-id: emc-infrastructure-laminates
    url: https://www.emctw.com/zh-TW/applications/index/Infrastructure
    checked: '2026-12-24'
- company: company-6274-tw
  role: 低損耗銅箔基板
  source:
    source-id: tuc-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=6274&year=115&mtype=F&
    checked: '2026-12-24'
- company: company-6213-tw
  role: 伺服器用超低損耗板材
  source:
    source-id: iteq-company-laminates
    url: https://www.iteq.com.tw/
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

銅箔與樹脂複合的高速低損耗板材。承載高速訊號的電路板材料。

## 採用條件與限制

CCL 是板材，PCB 是成板。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[高速銅箔基板](/next?focus=role-high-speed-laminate)。公司與各自的角色見本頁的「代表公司」。
