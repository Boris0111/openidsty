---
schema-version: research-v1
entity-id: product-ai-gpu-accelerator
kind: product
name-zh: AI GPU 加速器
aliases:
- GPU accelerator
summary: AI 加速器的比較要固定單顆、托盤或整櫃粒度。讀表以 NVIDIA B300、Rubin 與 AMD MI355X 為樣本。
reviewed: '2026-12-05'
definition: 整合運算核心、記憶體介面與互連的通用加速器晶片或模組。
purpose: 提供可程式化的通用 AI 算力。
boundary: 晶片本身不含 HBM 製造、封裝代工與整櫃整合。
adoption-conditions:
- 以相同模型、精度、批次大小與軟體版本比較實測。跨出單顆 GPU 時，另核對互連拓樸與散熱配置。
bottlenecks:
- HBM 與先進封裝供給
- 整櫃供電與散熱條件
substitution-limits:
- 與客製 ASIC 的取捨依工作負載與總持有成本，不能一概而論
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
gaps: []
---

## 定義與用途

AI 加速器的比較要固定單顆、托盤或整櫃粒度。讀表以 NVIDIA B300、Rubin 與 AMD MI355X 為樣本。

## 採用條件與限制

以相同模型、精度、批次大小與軟體版本比較實測。跨出單顆 GPU 時，另核對互連拓樸與散熱配置。

## 供應角色與公司

[輝達](/next?focus=company-nvda)、[超微](/next?focus=company-amd)。可讀[平台換代專題](/next?focus=research-hbm4-platform-adoption)比較對應型號與出貨階段。
