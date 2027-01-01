# 公司識別與關係維護

新版公司的穩定身分、aliases、listing 及官方識別只維護 `industry-map/companies/`；格式唯一規範在 [Schema](../industry-map/README.md)。目前 95 家基本索引保留原 100 筆角色與舊 ticker／PRIVATE 映射，不把遷移當新一輪研究。改名或換代號時保留 entity-id，未上市公司 listings 為空。

`data/company-research.yaml` 暫留為舊 API 匯入相容輸入與舊企業關係來源。不要在兩處各自維護新研究；新投影依 registry 身分解析，既有關係仍保留原證據與狀態。以下說明舊關係欄位，並非新版另一份 Schema。

每筆關係須有唯一 id、canonical source／target ticker、kind、direction、review_status、relevance、evidence、reason、source_url、checked。source／target 必須存在於地圖。

- supply：supplier → customer，僅 one_way。它描述供應交付方向，不描述事件影響方向。
- partner：one_way 或 two_way，依具體合作承諾記錄；雙邊合作使用 two_way。
- confirmed：官方資料明確指認兩個主體及關係；不能只因人工審核就把 inference 升格。
- candidate：待驗證，預設隱藏；保留 inference 與原始理由，圖上以虛線顯示。
- relevance：high 為該業務的關鍵直接角色，medium 為直接但影響程度未充分量化的合作，low 為有限的直接關聯，unknown 為尚無足夠判斷。`relevance_reason` 說明研究判斷；不是營收占比、市值、tier、證據強度或連結數。

初始資料刻意只列少量有官方來源的案例，不代表完整企業網路。候選「台積電—鴻海」僅由同一 AI 工廠專案共同被提及而產生，**needs verification**，不宣稱已存在直接雙邊合作。節點大小不會因其共同提及就變大。

CIK 可由 [SEC 官方 ticker mapping](https://www.sec.gov/files/company_tickers_exchange.json) 查核；事件主體優先使用官方 issuer，正文提及另外保存，比對方式見下一節。

## 事件提及的公司

研究服務以**目前已發布研究版本**的全部公司名稱、別名與代號，比對事件的標題與保存的內文（`backend/app/company_mentions.py`）。不需要 legacy key，也不看公司是否列在環節檔。

- 中文名稱以字串比對，臺／台視為相同。
- 英文名稱須有 token 邊界，以免 AMD 誤命中 AMDOCS；大小寫須與登記相同，另接受字首大寫與全大寫。「micron」、「coherent」是一般單字，不算提及。
- 字母代號不論長度，都須全大寫。`ON`、`MU` 有效，「on」、「On」無效。數字代號須含市場後綴。
- 同一位置只採用最長的名稱，「新思科技」不會標成思科。
- 同一名稱指向兩家公司時不採用。

例外維護在 `data/company-mention-rules.yaml`，隨程式部署，不需要發布研究。每項都要寫 `reason`：

| 區段 | 用途 |
|---|---|
| `ignore` | 不單獨作為依據的名稱，例如代號 `FORM`；該公司其他名稱不受影響 |
| `not-phrases` | 先比對的排除詞，例如「算力成」、`SK ON` |
| `needs-nearby` | 名稱多半是一般用語，前後 40 個字元內有列出的線索才算，例如「創意」要有「營收」 |
| `unless-nearby` | 前後 40 個字元內有列出的線索時，簡稱指的是別家公司，例如談 MLCC 的「三星」 |
| `extra` | 只用於新聞的簡稱，例如「三星」；不寫進公司別名 |

修改清單或別名後，執行 `pytest backend/tests/test_company_mentions.py`，它會確認清單引用的公司存在，且每家公司仍找得到。既有事件要等下一次部署才會更新：`initialize` 會執行 `python -m app.source_links`。發布新別名後想立即更新舊事件，手動執行同一指令。

`python -m app.source_links --compare` 只讀取、不寫入，列出每家公司的事件數會如何增減、各五則樣本標題，以及只靠字母代號命中的全部事件。改規則前後用它抽查。
