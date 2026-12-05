---
schema-version: research-v1
entity-id: research-hbm4-platform-adoption
kind: research
name-zh: 從 GB300 到 Rubin，哪些 HBM 供應已經進入商用？
summary: Rubin 採用 HBM4。三家記憶體廠皆已公告商用出貨，具體的平台與料號進度須分開看。
aliases:
- HBM4 商用
- Rubin 供應鏈
- GB300 HBM3E
- AI 機櫃換代
reviewed: '2026-12-05'
related-ids:
- product-ai-gpu-accelerator
- product-hbm-stack
- product-ai-rack-system
- product-2p5d-interposer-package
- application-ai-rack-power
- application-ai-rack-cooling
- application-ai-networking
- company-nvda
- company-amd
- company-mu
- company-000660-ks
- company-005930-ks
- company-tsmc
- company-smci
- company-dell
- company-2382-tw
claims:
- id: nvl72-memory
  statement: GB300 NVL72 採用 B300 與 HBM3E，Vera Rubin NVL72 採用 Rubin GPU 與 HBM4。兩個公開參考配置的運算托盤均為 4 顆 GPU。
  confidence: well-supported
  conditions:
  - 比較採原廠兩代 NVL72 的參考托盤配置。
  reviewed: '2026-12-05'
  evidence:
  - source-id: nvidia-gb300-reference
    url: https://docs.nvidia.com/reference-architectures/nvl72-ai-factory/components
    locator: NVIDIA GB300 NVL Compute Tray
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 兩代硬體參考文件所載配置
  - source-id: nvidia-rubin-reference
    url: https://docs.nvidia.com/reference-architectures/vera-rubin-nvl72-ai-factory/system-hardware
    locator: NVIDIA Vera Rubin Compute Tray／Table 2
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 兩代硬體參考文件所載配置
- id: mi350x-memory
  statement: MI355X 為 CDNA 4 加速器，官方列出每顆 288 GB HBM3E、峰值頻寬 8 TB/s。AMD 點名 Micron 與 Samsung Electronics 為 MI350 系列的 HBM3E 來源。
  confidence: well-supported
  conditions:
  - 峰值以 MI355X 單顆規格計，供應商名單適用 MI350 系列。
  reviewed: '2026-12-05'
  evidence:
  - source-id: amd-mi350-specifications
    url: https://www.amd.com/en/blogs/2025/amd-instinct-mi350-series-and-beyond-accelerating-the-future-of-ai-and-hpc.html
    locator: Powering Tomorrow’s AI Workloads；The Numbers That Matter
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 2025 年 MI350 系列首發資料
- id: hbm4-shipment-stages
  statement: Micron 公告首季已大量出貨為 Vera Rubin 設計的 36 GB、12 層 HBM4。同次公告另披露 48 GB、16 層 HBM4 已送樣。
  confidence: well-supported
  conditions:
  - 以 2026-03-16 公告中的兩種產品階段為準。
  reviewed: '2026-12-05'
  evidence:
  - source-id: micron-hbm4-gtc-2026
    url: https://investors.micron.com/news/press-release/2026/Micron-in-High-Volume-Production-of-HBM4-Designed-for-NVIDIA-Vera-Rubin-PCIe-Gen6-SSD-and-SOCAMM2-03-16-2026/default.aspx
    locator: News highlights 與正文首兩段
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 2026-03-16 公告
- id: hbm4-volume-shipment
  statement: SK hynix 在 2026 年第二季業績公告表示 HBM4 當季開始大量出貨。
  confidence: well-supported
  conditions:
  - 已披露的出貨是產品線口徑。
  reviewed: '2026-12-05'
  evidence:
  - source-id: sk-hynix-earnings-research
    url: https://news.skhynix.com/en/q2-2026-business-results/
    locator: 正文 HBM4 出貨段
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 2026 年第二季實績
- id: hbm4-commercial-shipment
  statement: Samsung Electronics 在 2026 年 2 月公告開始量產 HBM4 並向客戶出貨，12 層配置標示 24–36 GB。
  confidence: well-supported
  conditions:
  - 以公告所述商用出貨與 12 層產品規格為準。
  reviewed: '2026-12-05'
  evidence:
  - source-id: samsung-hbm4-shipment-2026
    url: https://news.samsung.com/global/samsung-ships-industry-first-commercial-hbm4-with-ultimate-performance-for-ai-computing
    locator: 開頭與 Setting the Bar for Maximum Performance and Efficiency
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 2026-02-12 公告
- id: hbm4-base-die-collaboration
  statement: SK hynix 公告與台積電合作開發 HBM4 邏輯 base die，並優化 HBM 與 CoWoS 的整合。
  confidence: well-supported
  conditions:
  - 公告支持開發合作、base die 與封裝整合。
  reviewed: '2026-12-05'
  evidence:
  - source-id: skhynix-hbm-technical
    url: https://news.skhynix.com/en/sk-hynix-partners-with-tsmc-to-strengthen-hbm-technological-leadership/
    locator: 合作公告正文 HBM4 base die、CoWoS
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 2024 年合作公告所述開發
- id: gb300-rack-integration
  statement: Supermicro 的 SRS-GB300-NVL72 型錄列出 18 個運算節點、72 顆 B300 及機櫃內 CDU 配置。
  confidence: well-supported
  conditions:
  - 適用該型錄的 SRS-GB300-NVL72 配置。
  reviewed: '2026-12-05'
  evidence:
  - source-id: supermicro-srs-gb300
    url: https://www.supermicro.com/en/products/rack/srs-gb300-nvl72
    locator: Rack-Level Specifications／Rack Configuration 與 Liquid Cooling
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 查核日可取得的公開規格
- id: xe9712-gb300-integration
  statement: Dell XE9712 的 GB300 NVL72 手冊列出同櫃運算托盤、NVSwitch、供電與液路的上電順序。
  confidence: well-supported
  conditions:
  - 適用該安裝與服務手冊的 XE9712 配置。
  reviewed: '2026-12-05'
  evidence:
  - source-id: dell-xe9712-rack
    url: https://www.dell.com/support/manuals/en-us/poweredge-xe9712i/xe9712i_ism/rack-power-sequence?guid=guid-fca262ad-d755-445c-9efe-28a98dab5e10&lang=en-us
    locator: Rack Power Sequence
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 查核日可取得的公開手冊
- id: qct-gb300-power-demo
  statement: 光寶科與 QCT 展示在 QCT 的 GB300 NVL72 機櫃整合 33 kW power shelf。
  confidence: well-supported
  conditions:
  - 展示的機櫃與電源整合，QCT 是公告所列主體。
  reviewed: '2026-12-05'
  evidence:
  - source-id: liteon-qct-gb300-power-integration
    url: https://www.liteon.com/en/news/press-center/content/liteon-ocp-qct-2025
    locator: OCP Global Summit 展示與 QCT 整合段
    read-scope: 已讀所列公開段落。
    stance: supporting
    applicable-period: 2025 年 OCP Global Summit 展示
gaps: []
---

## 研究問題

從 GB300 到 Rubin，三家記憶體廠都已披露 HBM4 商用出貨。**就本文核對的文件，Micron 的 36 GB、12 層料號有最具體的公開平台定位。** 追蹤平台換代時，從記憶體出貨、封裝驗證再看到整櫃部署，可以知道公開證據已進展到哪一步。

## 從 GPU 到機櫃，變的是哪一段？

| 看什麼 | GB300 NVL72 | Vera Rubin NVL72 | 研究意義 |
| --- | --- | --- | --- |
| GPU 旁的記憶體 | B300 搭配 HBM3E | Rubin 搭配 HBM4 | 記憶體換代須配合控制器、封裝與平台驗證。 |
| 比較粒度 | 參考托盤有 4 顆 B300 | 參考托盤有 4 顆 Rubin | 單顆、托盤與整櫃各自比較。 |
| 機櫃交付 | 運算、交換、供電與液冷 | 換代後逐項核對新架構需求 | 場址接電、供水與驗收影響正式部署。 |

[GPU](/next?focus=product-ai-gpu-accelerator) 要快速讀取近端 [HBM](/next?focus=product-hbm-stack)。堆疊完成的記憶體經過[封裝整合](/next?focus=product-2p5d-interposer-package)與平台驗證，再與[機櫃的供電](/next?focus=application-ai-rack-power)、[液冷](/next?focus=application-ai-rack-cooling)和[叢集網路](/next?focus=application-ai-networking)一起交付。

## 哪些供應已進入商用？

| 公司 | 公開披露 | 怎麼解讀 |
| --- | --- | --- |
| [Micron](/next?focus=company-mu) | 2026 年 3 月公告為 Vera Rubin 設計的 36 GB、12 層 HBM4 當季開始大量出貨 | 同一份公告的 48 GB、16 層 HBM4 當時處於送樣。兩個料號進度分開追蹤。 |
| [SK hynix](/next?focus=company-000660-ks) | 2026 年第二季業績公告表示當季開始大量出貨 HBM4 | 可確認產品線的供應階段，後續追蹤具名平台。 |
| [Samsung Electronics](/next?focus=company-005930-ks) | 2026 年 2 月公告開始量產並向客戶出貨，另列 12 層 24–36 GB 產品規格 | 可確認商用出貨，個別料號的採用依具名披露判讀。 |

[AMD](/next?focus=company-amd) 在 MI350 系列官方說明點名 Micron 和 Samsung 提供 HBM3E，可以對應已命名的系列。封裝端則有 [SK hynix 與台積電](/next?focus=company-tsmc) 的 HBM4 base die 與 CoWoS 開發合作，補上運算與記憶體之間的製造步驟。

## 誰交付整機櫃？

| 公司與型號 | 已披露的交付 |
| --- | --- |
| [Supermicro SRS-GB300-NVL72](/next?focus=company-smci) | 型錄列 18 個運算節點、72 顆 B300 和機櫃內 CDU 配置。 |
| [Dell PowerEdge XE9712](/next?focus=company-dell) | GB300 NVL72 手冊列出供電、交換托盤、液路及運算托盤的上電程序。 |
| [廣達體系 QCT](/next?focus=company-2382-tw) | 光寶科公告與 QCT 展示 GB300 NVL72 的 33 kW 電源架整合。 |

## 判斷與限制

**下一步看高堆疊料號何時大量出貨，以及指定機櫃何時出現具名部署。** 前者驗證記憶體產品進度，後者把供電與散熱需求連到可核對的場址與時程。表中的資料是各文件所載的里程碑，供貨比例和客戶部署規模需要另有揭露。
