# Design

## Context

- `ingest.py` 的 `mentioned_companies()` 逐一比對舊公司表 `Company.aliases`，內容是環節檔的中文名、代號，加上 `data/company-research.yaml` 的別名。比對不分大小寫，代號也一樣。
- `source_ingestion.py` 的 `link_events()` 把 `Event.mentioned` 的代號經 `legacy_mappings` 換成公司 ID，寫入 `research.event_entity_links`。本機事件頁與公開事件檔都讀這張表。
- 135 家公司中有 40 家沒有舊代號對應，例如聯發科。它們不在舊公司表，現有路徑無法標示。
- 正式環境的 `initialize` 最後執行 `app.source_links`，以保存的事件重寫全部連結，但沿用舊的 `Event.mentioned`，也不執行 `ingest --reclassify`。

## Goals / Non-Goals

**Goals:**

- 修正標錯與漏標，並讓公司名稱與別名只有一個維護來源。
- 部署時自動更新既有事件，不需要額外的手動步驟。

**Non-Goals:**

- 不追求完全沒有誤判。只有少數名稱檢查鄰近線索，罕見的同名情況以例外清單處理。
- 不移除舊公司表與舊 API。

## Decisions

1. **在寫入連結時比對，名稱取自已發布研究版本。** `link_events()` 以 `research.entity_snapshots` 內公司的名稱、別名與上市代號比對標題與內文，直接得到公司 ID。不用 `entity_aliases`，因為它把只差大小寫的別名合併成一筆，而大小寫是判斷依據。這樣不需要經過舊代號，40 家公司也能標示，且連結必定指向該版本存在的公司。
   - 替代方案：把 135 家補進舊公司表。這會多一份要同步的資料，而且舊表的公司都預期有環節角色。

2. **單一比對模組。** 新增 `company_mentions.py`，輸入名稱清單與例外規則，輸出命中的公司。`mentioned_companies()` 改用同一模組，舊公司表仍供沒有研究版本的 `compose.yaml` 使用。`link_events()` 同時把 `Event.mentioned` 更新為有舊代號的命中公司，讓覆蓋統計與連結一致。

3. **比對規則。**

   | 類型 | 規則 |
   |---|---|
   | 中文名稱 | 子字串比對 |
   | 英文名稱 | 大小寫須與登記相同，另接受字首大寫與全大寫；需有英文 token 邊界 |
   | 字母代號，不限長度 | 全大寫，需有邊界 |
   | 含市場後綴的代號，例如 `2330.TW` | 完整比對，不接受單獨的數字 |

   英文名稱不採不分大小寫：Micron、Coherent、Oracle、SCREEN 都是一般單字。

   所有名稱與排除詞由長到短比對，一次掃描。同一位置取最長者，已被較長名稱用掉的文字不再命中較短名稱。這也避免每則事件逐一比對 135 家公司的別名。

4. **例外清單放在 `data/company-mention-rules.yaml`，隨 image 部署。** 與 `classification-rules.yaml` 相同，修改要經過 PR，不需要發布研究。每筆附理由，分五類：
   - `ignore`：不單獨作為依據的名稱或代號，例如 `APC`、`ESI` 等技術縮寫、`Onto`（英文標題常用字，全大寫的代號 `ONTO` 仍有效）、`FORM`（SEC 申報內文固定寫「FORM 8-K」）、「台灣半導體」。全名 FormFactor 與 Onto Innovation 仍可命中。
   - `not-phrases`：先吃掉的排除詞，例如「算力成」、「電力成」、「能力成」、「努力成」，「三星 SDI」、「三星電機」、「三星重工」，以及與代號同形的用語 `SK ON`、`ON/OFF`、`ON-state`、`MU-MIMO`。
   - `needs-nearby`：名稱本身多半是一般用語，前後 40 個字元內有指定線索才算提及，例如「創意」要有目標價、營收或 ASIC，`MPS` 要有電源。
   - `unless-nearby`：鄰近線索表示簡稱指的是別家公司時不算提及，例如談 MLCC 的「三星」是三星電機。
   - `extra`：只用於新聞比對的簡稱，例如三星電子的「三星」。不寫進公司別名，因為它也可能指集團其他公司，不適合當作研究與搜尋的身分。

   「創意」與「聯想」不列入 `ignore`，因為整個忽略會漏掉創意電子的新聞（第一輪演練漏 6 則）。「創意」若只用排除詞，第二輪演練 11 則仍有 3 則標錯，一般用法列不完，所以改用 `needs-nearby`；「聯想」的一般用法較固定，用排除詞。測試會確認每家公司至少留下一個可命中的名稱。

5. **沿用 `source_links` 更新既有事件。** 它已在正式與演練環境的 `initialize` 執行，且不抓取來源。改動後同一步驟就會重新比對，不新增指令。

## Risks / Trade-offs

- [全大寫的 `ON` 仍可能是一般用語，例如整句大寫的標題] → 已知用語列入 `not-phrases`，演練時檢查只靠代號命中的事件。不以代號長度排除，因為一、兩個字母也是正確代號，而且問題出在不分大小寫，不在長度。
- [例外清單無法列盡所有一般用語] → 演練時輸出每家公司前後的增減與樣本標題，由維護者閱讀後再補。
- [`source_links` 遇到其他工作持有 lock 時回 `skipped_overlap`，不會報錯] → 部署後核對輸出為 `complete` 且已處理全部事件；略過時手動重跑 `python -m app.source_links`。
- [之後發布新別名時，只有新抓取的事件套用] → 既有行為，下一次部署或手動執行 `source_links` 才更新舊事件。寫進文件。
- [內文只有摘錄，提到公司的段落可能沒有保存] → 不在本次處理。

## Migration Plan

1. 沒有資料庫遷移。依 `docs/research-deployment.md` 部署，`initialize` 會更新既有事件。
2. 公開網站等每日排程更新；當天已更新過時，隔天才會換檔。
3. 回退到舊 image 時不執行 `initialize`，已修正的連結會保留，但新抓取的事件會恢復舊規則。
