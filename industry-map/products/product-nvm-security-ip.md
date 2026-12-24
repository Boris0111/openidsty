---
schema-version: research-v1
entity-id: product-nvm-security-ip
kind: product
name-zh: 嵌入式記憶體與安全 IP
aliases:
- NVM IP
- security IP
summary: 晶片中儲存設定與安全金鑰的 IP。
reviewed: '2026-10-18'
definition: 可授權的嵌入式非揮發記憶體與安全功能。
purpose: 提供晶片的設定儲存與安全功能。
boundary: 與高速介面 IP 用途不同。
adoption-conditions:
- 製程平台驗證
bottlenecks:
- 導入時程
substitution-limits:
- 授權金與權利金時點不同
atlas:
  name-en: Embedded NVM and security IP
  plain: 放進晶片裡的小型記憶體和身分證。它讓晶片斷電後仍記得自己的設定、修正值和金鑰，也能產生像指紋一樣、每顆都不同的識別碼。
  why: 伺服器開機時要先確認晶片和韌體沒有被掉包，金鑰存在哪裡就很關鍵。這類 IP 要在每一種製程上重新驗證，授權後要等客戶的晶片量產出貨，才開始收權利金，所以這部分收入會比簽約晚出現。
  watch:
  - 在先進製程完成驗證的進度
  - 資料中心晶片採用硬體信任根的需求
  - 後量子加密標準的導入
  - 從授權簽約到開始收權利金的時間
listed-companies:
- company: company-3529-two
  role: 嵌入式記憶體與 PUF 安全 IP
  source:
    source-id: ememory-annual-report-2025
    url: https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=3529&year=115&mtype=F&
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

可授權的嵌入式非揮發記憶體與安全功能。提供晶片的設定儲存與安全功能。

## 採用條件與限制

與高速介面 IP 用途不同。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[記憶體與安全矽智財](/next?focus=role-memory-security-ip)。公司與各自的角色見本頁的「代表公司」。
