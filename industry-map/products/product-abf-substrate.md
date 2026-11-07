---
schema-version: research-v1
entity-id: product-abf-substrate
kind: product
name-zh: ABF 封裝載板
aliases:
- ABF substrate
- IC substrate
summary: 封裝內負責路由並連接到電路板的載板。
reviewed: '2026-11-07'
definition: 以 ABF 絕緣膜等材料製成的多層有機 IC 封裝載板。
purpose: 承接晶片封裝的訊號與供電並連到系統板。
boundary: ABF 膜、封裝載板、中介層與系統 PCB 是不同層次。
adoption-conditions:
- 配合指定封裝完成線路與可靠度認證
bottlenecks:
- 大尺寸、多層數的有效良率
substitution-limits:
- 不能由面積產能直接推估合格產出
claims:
- id: ic-components-substrate-guide
  statement: IC Components 將 IC 載板製造分為設計、層壓、線路與孔加工、表面處理及檢測。四階段十一工序是本研究用於閱讀 ABF 的整理。
  confidence: inference
  conditions:
  - 通用流程與設備能力須依實際疊構、料號及平台驗證。
  reviewed: '2026-11-07'
  evidence:
  - document-id: ic-components-substrate-guide
    version-id: reading-20261107
    locator: process-scope
    stance: supporting
    applicable-period: 2026-11-07 核讀公開產品說明，發布日未標示。
- id: atotech-substrate-desmear
  statement: MKS Atotech 說明其藥液可清潔、粗化載板表面，除膠渣設備可處理通孔與盲微孔。
  confidence: well-supported
  conditions:
  - 通用流程與設備能力須依實際疊構、料號及平台驗證。
  reviewed: '2026-11-07'
  evidence:
  - document-id: atotech-substrate-desmear
    version-id: reading-20261107
    locator: process-scope
    stance: supporting
    applicable-period: 2026-11-07 核讀公開產品說明，發布日未標示。
- id: kla-substrate-imaging
  statement: KLA 於 2024-10-15 介紹載板直接成像設備 Corus／Serena，以及缺陷檢測與量測設備 Lumina。
  confidence: well-supported
  conditions:
  - 通用流程與設備能力須依實際疊構、料號及平台驗證。
  reviewed: '2026-11-07'
  evidence:
  - document-id: kla-substrate-imaging
    version-id: reading-20261107
    locator: process-scope
    stance: supporting
    applicable-period: '2024-10-15'
- id: utechzone-substrate-inspection
  statement: 由田新技於 2021-08-06 說明其設備應用於 FC（ABF）載板外觀檢查。
  confidence: well-supported
  conditions:
  - 通用流程與設備能力須依實際疊構、料號及平台驗證。
  reviewed: '2026-11-07'
  evidence:
  - document-id: utechzone-substrate-inspection
    version-id: reading-20261107
    locator: process-scope
    stance: supporting
    applicable-period: '2021-08-06'
- id: machvision-substrate-inspection
  statement: 牧德科技在 IC 載板檢測設備目錄列有 Fine-Line AOI。
  confidence: well-supported
  conditions:
  - 通用流程與設備能力須依實際疊構、料號及平台驗證。
  reviewed: '2026-11-07'
  evidence:
  - document-id: machvision-substrate-inspection
    version-id: reading-20261107
    locator: process-scope
    stance: supporting
    applicable-period: 2026-11-07 核讀公開產品說明，發布日未標示。
- id: abf-material-build-up
  statement: 味之素官方說明 ABF 為增層載板的絕緣材料，其表面可配合雷射加工與直接鍍銅形成微細線路；ABF 膜不等於完整封裝載板。
  confidence: well-supported
  conditions:
  - 僅描述材料與製程角色，不推定各平台的配方、層數或交期。
  reviewed: '2026-11-05'
  evidence:
  - document-id: ajinomoto-abf-material-build-up
    version-id: public-reading-20261105
    locator: build-up
    stance: supporting
    applicable-period: 官方頁面未標發布日；2026-11-05 核讀之公開說明。
- id: ibiden-sap-microvia
  statement: Ibiden 官方產品頁說明 IC 載板採 SAP 微細線路及層間 Micro-Via 技術，應用包括資料中心處理器與 AI GPU。
  confidence: well-supported
  conditions:
  - 為廠商產品能力介紹，不代表已確認供貨給任何具名 GPU 客戶。
  reviewed: '2026-11-05'
  evidence:
  - document-id: ibiden-flip-chip-process
    version-id: public-reading-20261105
    locator: sap-microvia
    stance: supporting
    applicable-period: 官方頁面未標發布日；2026-11-05 核讀之公開說明。
- id: abf-lead-time-radar-001
  statement: TrendForce 在 2026-09-14 的 Weekly Radar 001 報告 ABF 載板交期為 48–56 週，均衡市場基準為 12 週。
  confidence: well-supported
  conditions:
  - well-supported 指可核對 TrendForce 當期報告內容，不代表所有廠商、規格與訂單的實際交期。
  - 僅適用該期評估，不以 2026-11-05 的閱讀日期更新資料期別；不能套用到 ABF 膜、玻纖布、設備或 HBM。
  reviewed: '2026-11-05'
  evidence:
  - source-id: trendforce-weekly-radar-public
    url: https://insights.trendforce.com/p/weekly-radar-001
    locator: 副標題與 This Week in 30 Seconds 第一點
    read-scope: 已讀公開文字中的 ABF 當期交期與均衡市場基準，未由文字推定未讀圖表的其他欄位。
    stance: supporting
    applicable-period: 2026-09-14 Weekly Radar 001
- id: abf-plant-plan
  statement: 味之素2026-05-07公告：ABF第三據點計畫2028年動工、2032年運轉。
  confidence: well-supported
  conditions:
  - 僅適用所述公司、產品範圍與資料期別；計畫及預測不等於已達成。
  reviewed: '2026-11-05'
  evidence:
  - document-id: ajinomoto-abf-third-plant-plan
    version-id: announcement-20260507
    locator: planned-operation
    stance: supporting
    applicable-period: 2026-05-07公告之未來建廠計畫
- id: eternal-booked-until
  statement: 財聯社2026-09-17引述高盛與長廣管理層交流：中高階ABF真空壓膜設備訂單排程延至2031年；報導稱該市場市占約95%。
  confidence: inference
  conditions:
  - 僅適用所述公司、產品範圍與資料期別；計畫及預測不等於已達成。
  reviewed: '2026-11-05'
  evidence:
  - source-id: cls-eternal-abf-20260917
    url: https://finance.sina.com.cn/jjxw/2026-09-17/doc-iniscvfz0400453.shtml
    locator: 報導正文
    read-scope: 已讀指定公開段落；未取得被轉述的私有報告或客戶訂單。
    stance: supporting
    applicable-period: 2026-09-16訪談報告／2026-09-17媒體報導
- id: tongtai-order-visibility
  statement: 民報2026-10-20引述東台董事長：高階PCB鑽孔設備訂單能見度至2027年底。
  confidence: inference
  conditions:
  - 僅適用所述公司、產品範圍與資料期別；計畫及預測不等於已達成。
  reviewed: '2026-11-05'
  evidence:
  - source-id: tongtai-drilling-orders-20261020
    url: https://www.peoplenews.tw/articles/economic-news/62631
    locator: 報導正文
    read-scope: 已讀指定公開段落；未取得被轉述的私有報告或客戶訂單。
    stance: supporting
    applicable-period: 2026-10-20採訪
- id: topoint-capacity-plan
  statement: MoneyDJ2026-08-20報導尖點規劃於2028年底將鑽針月產能提高至9,000萬支。
  confidence: inference
  conditions:
  - 僅適用所述公司、產品範圍與資料期別；計畫及預測不等於已達成。
  reviewed: '2026-11-05'
  evidence:
  - source-id: topoint-capacity-20260820
    url: https://www.moneydj.com/kmdj/news/newsviewer.aspx?a=9db9ba91-d45a-4eef-9b3f-84e664d6c872&c=MB06
    locator: 報導正文
    read-scope: 已讀指定公開段落；未取得被轉述的私有報告或客戶訂單。
    stance: supporting
    applicable-period: 2026-08-20報導之2028年底目標
- id: cowos-s-boundary
  statement: TSMC公開說明CoWoS-S以矽中介層整合邏輯晶片與HBM；CoWoS-R及CoWoS-L使用不同互連結構，不能共用完整矽中介層剖面。
  confidence: well-supported
  conditions:
  - 僅適用所述公司、產品範圍與資料期別；計畫及預測不等於已達成。
  reviewed: '2026-11-05'
  evidence:
  - document-id: tsmc-cowos-types
    version-id: public-reading-20261105
    locator: s-r-l
    stance: supporting
    applicable-period: 官方未標發布日；2026-11-05核讀
- id: flip-chip-interface
  statement: 南亞電路板官方說明覆晶載板作為晶片與電路板之間的電性介面，藉扇出連接不同接點密度。
  confidence: well-supported
  conditions:
  - 僅支持介面角色；不能由泛稱覆晶載板判定所有產品採ABF或特定GPU客戶。
  reviewed: '2026-11-05'
  evidence:
  - document-id: nanya-pcb-flip-chip-definition
    version-id: public-reading-20261105
    locator: interface
    stance: supporting
    applicable-period: 官方未標發布日；2026-11-05核讀
gaps:
- status: not-obtained
  reason: 2026-11-02 Weekly Radar 008 公開頁僅可讀摘要，完整表格要求免費訂閱；使用者提供圖片中的 ABF 數字尚未與可公開閱讀原文完成核對，不當作本期已驗證交期。
- status: not-researched
  reason: 尚未逐家核對代表公司在此產品的具體型號、客戶與收入；列名來自既有環節角色。
- status: not-researched
  reason: 供應商候選名單依參考圖轉錄，多數尚未逐家核對；圖上有缺口者不代表已驗證同等供應資格。
spec-diagram:
  as-of: '2026-11-05'
  position:
    chain:
    - items:
      - label: GPU／ASIC晶片
      - label: HBM記憶體
        ref: product-hbm-stack
    - items:
      - label: CoWoS-S型式封裝
        note: 邏輯與HBM整合到矽中介層，再連接載板
    - items:
      - label: 封裝成品
    - items:
      - label: 伺服器主機板
        ref: product-server-multilayer-pcb
    - items:
      - label: AI伺服器
    - items:
      - label: 雲端資料中心
    enters-at: 2
    entry-note: 在封裝組件接到有機載板的階段接入（oS）
    claim-refs:
    - cowos-s-boundary
    - flip-chip-interface
    gaps:
    - status: not-obtained
      reason: 官方公開頁支持S型式結構；CoW／oS完整製程文件仍待取得。此圖不是特定Rubin平台BOM。
  structure:
    depicts: CoWoS-S型式與有核心ABF載板研究示意；非特定GPU平台或固定層數
    assets:
    - asset-abf-cross-section-desktop
    - asset-abf-cross-section-mobile
    - asset-abf-layers-desktop
    - asset-abf-layers-mobile
    claim-refs:
    - cowos-s-boundary
    - abf-material-build-up
    gaps:
    - status: not-obtained
      reason: 原廠完整剖面圖未取得可核讀版本；依官方文字重繪研究示意，層數、尺寸與上下對稱不代表實際設計。
  process-guide:
    default: laminate
    phases:
    - id: design-core
      label: 設計與核心
      steps:
      - id: layout
        label: 疊構與佈線
        purpose: 定義層數、線寬與間距，決定訊號路徑和層間孔的位置。
        claim-refs:
        - ic-components-substrate-guide
      - id: core-stock
        label: 核心板備料
        purpose: 以玻纖布、樹脂和銅箔製備覆銅核心，作為兩側增層的基礎。列出的上游原料可沿材料流追查。
        parts:
        - node: core-laminate
        - node: core-laminate
          equipment: core-press
        - node: prepreg
        - node: copper-foil
        - node: glass-cloth
        - node: varnish
        - node: glass-yarn
        - node: resin
        - node: electrolytic-copper
        - node: silica
        claim-refs:
        - ic-components-substrate-guide
      - id: core-circuit
        label: 通孔與線路
        purpose: 鑽穿核心並使孔壁導電，再形成核心兩面的銅線路。
        parts:
        - node: core-build
        - node: core-build
          equipment: drill
        - node: core-build
          equipment: bit
        - node: core-build
          equipment: plate
        - node: core-build
          equipment: imager
        - node: plating-chemistry
        claim-refs:
        - ic-components-substrate-guide
    - id: build-up
      label: 逐層增層
      note: 依疊構重複
      steps:
      - id: laminate
        label: ABF 壓膜
        purpose: 將增層絕緣膜貼合於已有銅線路的表面，形成下一層的加工面。
        parts:
        - node: abf-film
        - node: build-up
          equipment: laminator
        claim-refs:
        - abf-material-build-up
      - id: laser-via
        label: 雷射開孔
        purpose: 以雷射在絕緣層開微孔，露出下層接點以供後續金屬化。
        parts:
        - node: build-up
          equipment: laser
        claim-refs:
        - abf-material-build-up
        - ibiden-sap-microvia
      - id: desmear
        label: 孔壁前處理
        purpose: 清除鑽孔殘渣並調整孔壁表面，準備沉積導電層。
        parts:
        - node: build-up
          equipment: wet-line
        claim-refs:
        - atotech-substrate-desmear
      - id: pattern-plate
        label: 圖形與鍍銅
        purpose: 以 SAP 為例，在導電種子層上用光阻界定圖形、鍍銅成線，再移除光阻與多餘種子層。
        parts:
        - node: photoresist
        - node: plating-chemistry
        - node: build-up
          equipment: imager
        - node: build-up
          equipment: wet-line
        - node: build-up
        claim-refs:
        - ibiden-sap-microvia
        - abf-material-build-up
    - id: outer
      label: 外層處理
      steps:
      - id: mask
        label: 防焊開窗
        purpose: 覆蓋需保護的外層線路，讓焊墊露出以利接合。
        parts:
        - node: solder-mask
        - node: finish
          equipment: imager
        - node: finish
      - id: pad-finish
        label: 焊墊表面處理
        purpose: 在外露焊墊形成保護層，表面處理方式依產品規格選用。
        parts:
        - node: surface-chemistry
        - node: finish
          equipment: finish-line
        claim-refs:
        - ic-components-substrate-guide
    - id: inspection
      label: 檢驗與出貨
      steps:
      - id: inspection
        label: 外觀檢查
        purpose: 檢查線路圖形與表面缺陷。光學檢查也可設於中間工序。
        parts:
        - node: substrate
          equipment: aoi
        claim-refs:
        - ic-components-substrate-guide
      - id: electrical-test
        label: 電性測試
        purpose: 依線路設計測試導通與絕緣，檢查成品有無開路或短路。
        parts:
        - node: substrate
          equipment: electrical-test
        - node: substrate
        claim-refs:
        - ic-components-substrate-guide
  stages:
  - id: raw
    label: 上游原料
  - id: material
    label: 材料
  - id: intermediate
    label: 中間材
  - id: process
    label: 製程與設備
  - id: product
    label: 成品
  nodes:
  - id: glass-yarn
    stage: raw
    kind: material
    label: 玻纖紗
    feeds:
    - glass-cloth
    suppliers:
    - name: 日東紡
      listing: 3110.T
      home: JP
    - name: 台玻
      listing: 1802.TW
      home: TW
    - name: 富喬
      listing: 1815.TW
      home: TW
    - name: AGY
      listing: null
      home: US
    gaps:
    - status: not-researched
      reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    - status: not-obtained
      reason: 原圖8→30週以上與約3.8倍未取得相符原文，不填交期。
    note: 低熱膨脹T玻纖；不等於低介電NE玻纖
  - id: resin
    stage: raw
    kind: material
    label: 樹脂原料
    feeds:
    - varnish
    - abf-film
    suppliers:
    - name: 三菱瓦斯化學
      listing: 4182.T
      home: JP
    - name: DIC
      listing: 4631.T
      home: JP
    - name: 日本化藥
      listing: 4272.T
      home: JP
    - name: 南亞塑膠
      listing: 1303.TW
      home: TW
    - name: 長春集團
      listing: null
      home: TW
    gaps:
    - status: not-researched
      reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    note: 環氧／BT等材料依料號選用，不代表所有配方相同
  - id: electrolytic-copper
    stage: raw
    kind: material
    label: 電解銅
    feeds:
    - copper-foil
    note: 大宗銅原料；未指定冶煉供應商
  - id: silica
    stage: raw
    kind: material
    label: 矽填料
    feeds:
    - varnish
    - abf-film
    suppliers:
    - name: Admatechs
      listing: null
      home: JP
    - name: Denka
      listing: 4061.T
      home: JP
    - name: 日鐵化學材料
      listing: null
      home: JP
    gaps:
    - status: not-researched
      reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    note: 球狀二氧化矽；用量與配方依材料而異
  - id: glass-cloth
    stage: material
    kind: material
    label: 玻纖布
    feeds:
    - prepreg
    suppliers:
    - name: 日東紡
      listing: 3110.T
      home: JP
    - name: 南亞塑膠
      listing: 1303.TW
      home: TW
    - name: 台玻
      listing: 1802.TW
      home: TW
    - name: 富喬
      listing: 1815.TW
      home: TW
    - name: 旭化成
      listing: 3407.T
      home: JP
    gaps:
    - status: not-researched
      reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    - status: not-obtained
      reason: 原圖交期與特定T-glass供應資格未逐家核對；不把所有玻纖布視為等效。
  - id: varnish
    stage: material
    kind: material
    label: 樹脂清漆
    feeds:
    - prepreg
    note: 樹脂、填料與硬化劑；由材料廠依配方調製
  - id: copper-foil
    stage: material
    kind: material
    label: 極薄銅箔
    feeds:
    - core-laminate
    suppliers:
    - name: 三井金屬
      listing: 5706.T
      home: JP
    - name: 古河電工
      listing: 5801.T
      home: JP
    - name: JX金屬
      listing: 5016.T
      home: JP
    gaps:
    - status: not-researched
      reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    note: 核心板表層銅
  - id: photoresist
    stage: material
    kind: material
    label: 乾膜光阻
    feeds:
    - core-build
    - build-up
    suppliers:
    - name: Resonac
      listing: 4004.T
      home: JP
    - name: 旭化成
      listing: 3407.T
      home: JP
    - name: 長興
      listing: 1717.TW
      home: TW
    - name: Qnity
      listing: Q
      home: US
    gaps:
    - status: not-researched
      reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    note: 線路成像；供應商及代號為待核對候選
  - id: plating-chemistry
    stage: material
    kind: material
    label: 電鍍／化學銅藥液
    feeds:
    - core-build
    - build-up
    suppliers:
    - name: MKS Atotech
      listing: MKSI
      home: US
      listed-as: MKS
    - name: 上村工業
      listing: 4966.T
      home: JP
    - name: JCU
      listing: 4975.T
      home: JP
    - name: MacDermid Alpha
      listing: ESI
      home: US
      listed-as: Element Solutions
    gaps:
    - status: not-researched
      reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    note: 通孔與線路鍍銅
  - id: abf-film
    stage: material
    kind: material
    label: ABF增層膜
    feeds:
    - build-up
    suppliers:
    - name: 味之素
      claim-refs: [abf-material-build-up, abf-plant-plan]
      listing: 2802.T
      home: JP
    - name: 積水化學
      listing: 4204.T
      home: JP
    - name: 晶化科技
      listing: null
      home: TW
    gaps:
    - status: not-researched
      reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    - status: not-obtained
      reason: 原圖配額、AI優先與漲價30%未取得一致原廠依據，暫不填供應徽章。
    note: 層間絕緣膜；其他廠商候選不表示與味之素ABF可直接替換
  - id: solder-mask
    stage: material
    kind: material
    label: 防焊油墨／乾膜
    feeds:
    - finish
    suppliers:
    - name: 太陽控股
      listing: 4626.T
      home: JP
    - name: Resonac
      listing: 4004.T
      home: JP
    gaps:
    - status: not-researched
      reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    note: 最外層保護
  - id: surface-chemistry
    stage: material
    kind: material
    label: 表面處理藥液
    feeds:
    - finish
    suppliers:
    - name: 上村工業
      listing: 4966.T
      home: JP
    - name: MKS Atotech
      listing: MKSI
      home: US
      listed-as: MKS
    - name: MacDermid Alpha
      listing: ESI
      home: US
      listed-as: Element Solutions
    - name: MEC
      listing: 4971.T
      home: JP
    gaps:
    - status: not-researched
      reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    note: 焊墊表面處理依產品規格選用
  - id: prepreg
    stage: intermediate
    kind: material
    label: 預浸材
    feeds:
    - core-laminate
    suppliers:
    - name: 三菱瓦斯化學
      listing: 4182.T
      home: JP
    - name: Resonac
      listing: 4004.T
      home: JP
    - name: Panasonic
      listing: 6752.T
      home: JP
    - name: 斗山
      listing: 000150.KS
      home: KR
    gaps:
    - status: not-researched
      reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    - status: not-obtained
      reason: 原圖以CCL交期指代預浸材；未取得此中間材交期，不填1.2–1.5倍。
    note: 玻纖布含浸樹脂並半硬化
  - id: core-laminate
    stage: intermediate
    kind: process
    label: 核心板CCL製備
    feeds:
    - core-build
    suppliers:
    - name: 三菱瓦斯化學
      listing: 4182.T
      home: JP
    - name: Resonac
      listing: 4004.T
      home: JP
    - name: Panasonic
      listing: 6752.T
      home: JP
    - name: 斗山
      listing: 000150.KS
      home: KR
    gaps:
    - status: not-researched
      reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    - status: not-obtained
      reason: 載板專用核心與一般CCL交期不同，未取得正常8–10週／目前12週以上配對。
    note: 預浸材與銅箔壓合形成核心；此節點包含製備工序
    equipment:
    - id: core-press
      label: 真空壓合機
      suppliers:
      - name: 北川精機
        listing: 6327.T
        home: JP
      - name: Bürkle
        listing: null
        home: DE
      gaps:
      - status: not-researched
        reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
  - id: core-build
    stage: process
    kind: process
    label: ① 核心板製程
    feeds:
    - build-up
    note: 鑽孔、通孔金屬化與核心線路形成；實際順序依製程設計
    equipment:
    - id: drill
      label: 機械鑽孔機
      suppliers:
      - name: Via Mechanics
        listing: null
        home: JP
      - name: 大量
        listing: 3167.TWO
        home: TW
      - name: 東台
        claim-refs: [tongtai-order-visibility]
        listing: 4526.TW
        home: TW
      - name: 大族數控
        listing: 301200.SZ
        home: CN
      gaps:
      - status: not-researched
        reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
      note: 2027年底是東台訂單能見度，不是全組設備交期
    - id: bit
      label: 鑽針
      suppliers:
      - name: Union Tool
        listing: 6278.T
        home: JP
      - name: 尖點
        claim-refs: [topoint-capacity-plan]
        listing: 8021.TW
        home: TW
      - name: 鼎泰高科
        listing: 301377.SZ
        home: CN
      gaps:
      - status: not-researched
        reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
      note: 2028年底9,000萬支／月是尖點目標，非目前產量
    - id: plate
      label: 電鍍線
      suppliers:
      - name: MKS Atotech
        listing: MKSI
        home: US
        listed-as: MKS
      - name: 上村工業
        listing: 4966.T
        home: JP
      gaps:
      - status: not-researched
        reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    - id: imager
      label: 曝光機／LDI
      suppliers:
      - name: 牛尾電機
        listing: 6925.T
        home: JP
      - name: SCREEN
        listing: 7735.T
        home: JP
      - name: ORC
        listing: null
        home: JP
      - company: company-klac
        claim-refs: [kla-substrate-imaging]
      gaps:
      - status: not-researched
        reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
  - id: build-up
    stage: process
    kind: process
    label: ② 增層製程
    feeds:
    - finish
    note: 壓膜 → 雷射微孔 → 除膠渣與金屬化 → 線路形成；按設計重複增層
    equipment:
    - id: laminator
      label: 真空壓膜機
      suppliers:
      - name: 長廣
        claim-refs: [eternal-booked-until]
        listing: 7795.TWO
        home: TW
      gaps:
      - status: not-researched
        reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
      status:
        level: tight
        basis: booked-until
        booked-until: '2031'
        summary: 2026-09-17財聯社引述高盛訪談：長廣中高階設備排程至2031年；不是所有壓膜機的交期。
        claim-refs:
        - eternal-booked-until
    - id: laser
      label: 雷射鑽孔機
      suppliers:
      - name: Via Mechanics
        listing: null
        home: JP
      - name: 三菱電機
        listing: 6503.T
        home: JP
      - name: MKS ESI
        listing: MKSI
        home: US
        listed-as: MKS
      - name: 大族數控
        listing: 301200.SZ
        home: CN
      gaps:
      - status: not-researched
        reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
      note: 原圖部分設備逾30個月未取得可核對原文
    - id: wet-line
      label: 除膠渣／鍍銅線
      suppliers:
      - name: MKS Atotech
        claim-refs: [atotech-substrate-desmear]
        listing: MKSI
        home: US
        listed-as: MKS
      - name: 上村工業
        listing: 4966.T
        home: JP
      gaps:
      - status: not-researched
        reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    - id: imager
      label: 曝光機／LDI
      suppliers:
      - name: 牛尾電機
        listing: 6925.T
        home: JP
      - name: SCREEN
        listing: 7735.T
        home: JP
      - name: ORC
        listing: null
        home: JP
      - company: company-klac
        claim-refs: [kla-substrate-imaging]
      gaps:
      - status: not-researched
        reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
  - id: finish
    stage: process
    kind: process
    label: ③ 防焊與表面處理
    feeds:
    - substrate
    note: 防焊成像、焊墊表面處理與後段檢驗；非比例研究示意
    equipment:
    - id: imager
      label: 曝光機
      suppliers:
      - name: 牛尾電機
        listing: 6925.T
        home: JP
      - name: SCREEN
        listing: 7735.T
        home: JP
      - name: ORC
        listing: null
        home: JP
      gaps:
      - status: not-researched
        reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    - id: finish-line
      label: 表面處理線
      suppliers:
      - name: 上村工業
        listing: 4966.T
        home: JP
      - name: MKS Atotech
        listing: MKSI
        home: US
        listed-as: MKS
      gaps:
      - status: not-researched
        reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
  - id: substrate
    stage: product
    kind: product
    label: ABF載板
    suppliers:
    - company: company-4062-t
    - company: company-3037-tw
    - company: company-8046-tw
    - company: company-3189-tw
    - name: 三星電機
      listing: 009150.KS
      home: KR
    - name: AT&S
      listing: ATS.VI
      home: AT
    gaps:
    - status: not-researched
      reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    note: 承接封裝互連，再連到系統PCB；交期為下列歷史期別
    status:
      level: tight
      basis: lead-time
      normal:
        low: 12
        unit: week
      current:
        low: 48
        high: 56
        unit: week
      summary: 資料期別2026-09-14，TrendForce Weekly Radar 001；正常欄採其均衡市場基準，非所有廠商報價。此為歷史觀察，不代表今日報價。
      claim-refs:
      - abf-lead-time-radar-001
    equipment:
    - id: aoi
      label: 外觀與線路檢查設備
      suppliers:
      - company: company-klac
        claim-refs: [kla-substrate-imaging]
      - name: 由田
        claim-refs: [utechzone-substrate-inspection]
        listing: 3455.TWO
        home: TW
      - name: 牧德
        claim-refs: [machvision-substrate-inspection]
        listing: 3563.TW
        home: TW
      gaps:
      - status: not-researched
        reason: 依原圖列為待核對的供應能力候選；尚未逐家核對ABF適用料號、上市身分與替代資格，不表示具名供貨。
    - id: electrical-test
      label: 電性測試設備
      gaps:
      - status: not-researched
        reason: 原圖將 AOI 與電測合列，尚待核對 ABF 電性測試設備的型號及供應商。
---

## 定義與用途

以 ABF 絕緣膜等材料製成的多層有機 IC 封裝載板。承接晶片封裝的訊號與供電並連到系統板。

味之素的官方材料說明將 ABF 定位為增層絕緣材料，並說明其表面可配合雷射加工與鍍銅。這支持材料角色，不提供特定產品的完整剖面、層數或平台認證。

## 採用條件與限制

ABF 膜、封裝載板、中介層與系統 PCB 是不同層次。採用與替代判斷是研究分類推論，須以指定平台、料號與驗收資料核對。

交期研究目前可公開核對到 TrendForce 2026-09-14 第 001 期的 ABF 評估：48–56 週，相對均衡市場基準 12 週。此為歷史研究主張，不是目前所有載板的交期；第 008 期的完整表格仍待原文核對。兩期不可因數字相同就視為已完成本週查核。

## 供應角色與公司

屬於[IC 封裝載板](/next?focus=role-ic-substrate)。依既有環節角色列入的代表公司：[Ibiden](/next?focus=company-4062-t)、[Shinko](/next?focus=company-private-shinko)、[欣興](/next?focus=company-3037-tw)、[南電](/next?focus=company-8046-tw)、[景碩](/next?focus=company-3189-tw)。這是分類基準，各公司在此產品的具體型號、客戶與收入待逐家深研核對。


## 規格圖解閱讀界線

圖解限定CoWoS-S型式的研究示意，層數與比例非實際設計。原圖的時效數字改放在主張與節點，未核實者明示缺口。成品採Boris選定的TrendForce 2026-09-14口徑，約4–4.7倍；查核日不代表交期資料已更新到11月。候選供應商尚待逐家驗證，不代表特定客戶交易。
