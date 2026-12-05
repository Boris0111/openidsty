# ai-rack-explorer Specification

## Purpose

研究定稿後，用同一份產品資料把整機櫃的零件位置轉成可探索的閱讀路徑。提供一座 GB300 NVL72 的參考示意，可在圖與 2D 清單切換並讀到研究。使用核對的零件名稱與產品 ID。

## Requirements

### Requirement: 機櫃零件連結至同版研究

系統 MUST 提供 GB300 NVL72 的可操作 3D 參考圖及等價的 2D 清單，零件連回已驗證的同版產品、公司與證據。

#### Scenario: 機櫃零件連結至同版研究

- **WHEN** 在手機或以鍵盤選擇機櫃零件
- **THEN** 可以透過清單選到和 3D 相同的零件並開啟對應研究。
