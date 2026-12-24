---
schema-version: research-v1
entity-id: application-chip-integration
kind: application
name-zh: 晶片與記憶體整合封裝
aliases:
- advanced packaging
summary: 把運算晶片、HBM 與載板整合成可上板的封裝。
question: 晶片、記憶體與電路板，怎麼一層層接起來？
atlas-order: 5
atlas-name: 封裝與載板
reviewed: '2026-11-24'
definition: 把運算晶片、HBM 與載板整合成可上板的封裝。
purpose: 分開中介層整合、委外封裝與封裝載板三層，辨認各自的供應者。
boundary: 中介層／RDL、封裝載板、D2D 介面與系統電路板是不同層次；封裝能力不等於載板或系統板能力。
adoption-conditions:
- 量產需同時有已知良品 die、封裝良率、可靠度與客戶驗收
- 載板線寬／線距、micro-via、翹曲與可靠度需配合指定封裝認證
bottlenecks:
- 大型封裝的路由、翹曲、熱應力與測試可及性共同限制整合
- 大尺寸多層載板的有效產出要扣除良率與認證
substitution-limits:
- 不同中介層與互連結構不能當同一選項比較
- 玻璃核心等材料方案不能由樣品推定已替換既有有機載板
flow-steps:
- label: 晶片層
  note: 運算晶片與 HBM 堆疊
- label: 中介層
  note: 矽中介層或 RDL 重布線把晶片與 HBM 接在一起
  products: [product-2p5d-interposer-package]
- label: 封裝載板
  note: 覆晶封裝把晶片接到 ABF 載板，提供對外接點
  products: [product-flip-chip-package-service, product-abf-substrate]
- label: 系統板
  note: 封裝再接到伺服器電路板
claims: []
gaps:
- status: not-obtained
  reason: "公開產品資料支援分層比較；同條件規格、認證、良率與成本另核。"
---

## 定義與用途

[2.5D 中介層封裝](/next?focus=product-2p5d-interposer-package)、[覆晶與委外封裝服務](/next?focus=product-flip-chip-package-service)與[ABF 封裝載板](/next?focus=product-abf-substrate)各有交付。向下連到[伺服器多層 PCB](/next?focus=product-server-multilayer-pcb)，往製程查看[載板增層介電膜](/next?focus=product-substrate-build-up-dielectric)、[載板雷射微孔設備](/next?focus=product-substrate-laser-microvia-drill)和[載板線路曝光設備](/next?focus=product-substrate-patterning-lithography)。完整條件與案例見[先進封裝與 ABF 載板的規格傳導](/next?focus=research-chip-integration-abf-demand)。

把運算晶片、HBM 與載板整合成可上板的封裝。分開中介層整合、委外封裝與封裝載板三層，辨認各自的供應者。對應既有環節：[先進封裝](/next?focus=segment-advanced-packaging)、[ABF 載板](/next?focus=segment-substrate)。

可比較的供應角色：[中介層與 2.5D／3D 整合](/next?focus=role-interposer-integration)、[委外封裝](/next?focus=role-osat-assembly)、[IC 封裝載板](/next?focus=role-ic-substrate)。

## 採用條件與限制

分類依「是否扮演可彼此替換的供應角色」切分；代表公司依既有環節角色列出，不代表已核對產品能力、客戶或收入。
