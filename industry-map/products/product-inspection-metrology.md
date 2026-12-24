---
schema-version: research-v1
entity-id: product-inspection-metrology
kind: product
name-zh: 量測與缺陷檢測設備
aliases:
- metrology
- inspection
summary: 找出製程偏差與缺陷的設備。
reviewed: '2026-10-18'
definition: 量測關鍵尺寸、疊對與缺陷的設備。
purpose: 支撐良率提升與製程控制。
boundary: 與製程設備、測試設備分工。
adoption-conditions:
- 靈敏度與取樣策略驗證
bottlenecks:
- 檢測時間
substitution-limits:
- 不能由製程設備出貨直接推估
atlas:
  name-en: Inspection and metrology equipment
  plain: 晶圓廠的品檢員。有的找出刮痕、灰塵等缺陷，有的測量線寬、厚度和對位有沒有偏差，讓工程師及早修正。
  why: 晶圓要經過很多道工序，問題愈晚發現，報廢的成本就愈高。新製程剛開始量產時檢查最頻繁，良率穩定後會減少一些；先進封裝也開始需要晶圓等級的檢查，帶來新的用途。
  watch:
  - 新製程量產初期的檢測強度
  - 先進封裝的檢測需求
  - 電子束與光學檢測的分工
  - 出口管制對出貨地區的影響
listed-companies:
- company: company-klac
  role: 檢測與量測設備
  source:
    source-id: klac-10k-fy2026
    url: https://www.sec.gov/Archives/edgar/data/319201/000031920126000027/klac-20260630.htm
    checked: '2026-12-24'
- company: company-onto
  role: 量測與檢測設備
  source:
    source-id: onto-product-lineup
    url: https://ontoinnovation.com/products
    checked: '2026-12-24'
- company: company-amat
  role: 量測與檢測設備
  source:
    source-id: amat-annual-report-2025
    url: https://www.sec.gov/Archives/edgar/data/6951/000119312526027318/d54380dars.pdf
    checked: '2026-12-24'
claims: []
gaps:
- status: not-researched
  reason: 尚未逐家核對各公司在此產品類別的料號、交付範圍與客戶認證。
---

## 定義與用途

量測關鍵尺寸、疊對與缺陷的設備。支撐良率提升與製程控制。

## 採用條件與限制

與製程設備、測試設備分工。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

## 供應角色與公司

屬於[量測與檢測](/next?focus=role-process-control)。公司與各自的角色見本頁的「代表公司」。
