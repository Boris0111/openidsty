# 合併前驗收紀錄

2026-12-24 於 `add-supply-chain-atlas` 的 worktree 執行，時間採 UTC。最終內容提交為 `34460a2734e95bca65cb77d4575238e858ba9f50`。

閱讀驗收後的介面修改（公司按鈕、移除獨立產品頁）最終提交為 `d4c46438e`，只改前端、文件與規格，地圖內容與已發布版本不變；該版本的複查見「閱讀驗收回饋」。

部分檢查在前一個提交 `1a1a5e9c7eb2154961f2d0cd7a13b5b773c34f07` 或更早執行，表中「執行版本」欄有標示。兩個提交之間只改了 62 個公司檔各一行 `gaps` 文字，程式與測試沒有變動。

## 自動檢查（6.1）

| 檢查 | 指令 | 執行版本 | 結果 |
| --- | --- | --- | --- |
| 地圖驗證 | `python scripts/validate_map.py` | `34460a2` | 通過：17 個環節、7 個題材、318 筆來源 |
| Validator 測試 | `python tests/run_validator_tests.py` | `34460a2` | 通過：1 個合法基準（2 種模式）、66 類失敗案例 |
| Schema、內容與研究工具測試 | `python -m unittest discover -s tests -p "test_*.py"` | `34460a2` | 282 個通過 |
| 後端，PostgreSQL 組 | `pytest`（9 個檔案，隔離的本機 PostgreSQL） | `1a1a5e9` 以前 | 74 個通過 |
| 後端，其餘 | `pytest` | `1a1a5e9` 以前 | 見下方說明 |
| 後端，容器內 PostgreSQL 套件 | `python scripts/research_drill.py pg-check --commit 1a1a5e9… --suite all` | `1a1a5e9` | 173 個通過、3 個略過，632 秒，受保護服務未變動 |
| 前端型別與單元測試 | `npm run typecheck`、`npm run test:unit` | `1a1a5e9` 以前 | 型別通過、24 個通過 |
| 離線 E2E | `npm run build`、`npm run test:e2e:offline` | `1a1a5e9` 以前 | 81 個通過 |
| 合成快照的靜態版 | `npm run build:static -- --no-crawl`、`npm run test:e2e:static` | `1a1a5e9` 以前 | 52 個通過 |
| 演練快照的靜態版逐頁瀏覽 | `npm run build:static -- --snapshot ../public-snapshot/070fc30d-…` | `34460a2` | 497 個通過、10 個略過（只適用合成快照） |
| 快照與 API 一致性 | `node scripts/snapshot-parity.mjs --snapshot … --api http://127.0.0.1:8016` | `34460a2` | 比對 7,026 筆，差異 0 |
| 演練站唯讀 E2E | `E2E_BASE_URL=http://127.0.0.1:3016 RESEARCH_E2E=1 npx playwright test research-navigation research-content research-cache research-watchlist` | `34460a2` | 9 個通過、**2 個失敗**，見下方說明 |

說明：

- **後端其餘測試分兩次完成。** 第一次跑到 281／325 時因本機記憶體不足被系統中止，當時 264 個通過、16 個略過、1 個失敗；剩下的 11 個檔案重跑後 46 個通過、7 個略過。失敗的是 `test_managed_git_does_not_touch_development_index_or_allow_schema_edits`，它會比對 worktree 的 git index，當時同時有 git 指令在執行，這是可能原因；原始錯誤訊息沒有留下，單獨重跑通過。
- **演練站 E2E 的 2 個失敗是同一句斷言**（`research-content.spec.ts` 的桌機與手機各一次）：它預期雙鴻公司頁出現「出貨量、具名客戶與各產品收入都沒有揭露」。這句話在 `origin/main` 的 `industry-map/` 已不存在，本 change 也沒有改過這個測試檔，因此是既有的過時測試。該句之後的斷言沒有執行到。後續處理見「閱讀驗收回饋」。
- 會寫入草稿或觸發來源抓取的 live E2E（editor、owner、source-updates 等）沒有在演練站執行。

## 演練部署與發布（6.2）

| 項目 | 結果 |
| --- | --- |
| 部署 | `deploy-rehearsal --commit 34460a2…`，82.9 秒。API 與 Web image 由 `1a1a5e9c7eb2` 換成 `34460a2734e9`，Alembic `0018 → 0018`，52 張資料表都沒有變動 |
| Smoke | health、release、next、containers、alembic、working_dir 六項通過，受保護服務未變動 |
| 首次換版 | `deploy-rehearsal --commit 1a1a5e9…`，116.3 秒，從舊程式 `a97894bab2a0` 換成本 change；六項 smoke 通過，只有 `public.sources` 由 278 列變成 356 列 |
| 發布 | 首次發布 `a2ff7212-62be-5206-881e-982313462df6`（generation 9）；最終內容發布為 **`070fc30d-d026-5d8d-ac5e-aae55ee82ce8`**（generation 10，2026-12-24T13:41:16Z），研究 Git commit `fbecfbe810dd449b80da1a25090a558407e70061` |
| 快照 | 135 家公司、71 個產品、67 個角色、12 個應用、246 份文件、14 個資產，外洩檢查 0 筆 |
| 讀取發布前版本 | 新程式讀取 `5d18ab86-b7d5-5b3a-9cbf-9bb635eec227` 與 `b9a9e4ae-ed67-5ef7-a31a-68c6c6ddadb6`，atlas、產品與公司都回 200。`5d18ab86…` 在新介面顯示 12 層、71 個產品，HBM 詞條只出現「定義」，沒有頁面錯誤 |
| Atlas 回應 | 102,308 bytes，gzip 後 34,228 bytes |
| 讀取時間（各 21 次，本機） | API 中位數 58 ms、p95 64 ms；經 Web proxy 中位數 62 ms、p95 92 ms |

演練環境沿用 `reduce-idle-polling` 留下的 `industryflow-research-drill`，沒有重新還原備份。沒有執行部署回退演練。

## 閱讀驗收回饋（7.1–7.3）

維護者的決定：公司標籤改成按鈕形式；移除獨立產品頁，內容不併入詞條。

**移除產品頁的影響**

- 站內產品連結（搜尋、目錄、公司頁、角色頁、關係圖、研究內文、收藏）與舊產品網址都開啟圖鑑詞條。
- 網站不再顯示產品的交付邊界、採用條件與替代限制（71 個）、附來源的主張（28 個產品、95 條）與專文（15 個）。這些內容仍在 `industry-map/products/`、讀取 API 與快照檔案中。
- 角色頁與關係圖的 75 個「查看主張與來源」連結都指向公司頁，不受影響。
- 產品不再提供新增收藏；既有產品收藏保留並開啟詞條。

**最終版本的檢查**

| 檢查 | 結果 |
| --- | --- |
| 前端型別、單元測試、build | 通過，24 個單元測試 |
| 離線 E2E | 84 個通過 |
| 合成快照的靜態版 | 54 個通過 |
| 演練部署 | `deploy-rehearsal` 119.9 秒，smoke 通過，受保護服務未變動 |
| 演練快照的靜態版逐頁瀏覽 | 497 個通過、12 個略過（只適用合成快照）；71 個舊產品網址都轉到已展開的詞條 |
| 快照與 API 一致性 | 比對 7,026 筆，差異 0 |
| 演練站唯讀 E2E | navigation、content、cache、watchlist、service 共 17 個；16 個直接通過，1 個修正過時斷言後重跑通過 |

- 實作中發現靜態版在總覽內搜尋產品時，框架會在導覽後把頁面捲回頂端。產品網址加上 `#entry-…` 錨點後修正，並新增靜態測試；拿掉錨點時該測試會失敗。
- 演練站 E2E 有兩處斷言引用雙鴻公司頁已不存在的文字（「出貨量、具名客戶與各產品收入都沒有揭露」、「研發措辭」），在 `origin/main` 就已過時。因同一測試檔需配合產品頁移除而修改，一併換成現行內容。前文「自動檢查」記錄的 2 個失敗即為前者。
- 後端與地圖自 `34460a2` 之後沒有變動，未重跑其測試。

## 閱讀走查（6.3）

演練站與靜態版各以 1440px、390px 走查，共 76 項檢查通過，截圖 40 張存於 `.work/atlas-acceptance/`（未納入版本控制）。

| 路徑 | 檢查結果 |
| --- | --- |
| 總覽 → HBM → 公司 → 返回 | 12 層、71 個產品；HBM 依序顯示白話解釋、定義、為什麼重要、觀察重點、代表公司；返回後詞條仍展開且在畫面內 |
| 公司頁 → 代表產品 → 返回 | 開啟該產品詞條，標題在畫面內；返回後回到公司頁 |
| 舊產品網址、總覽內搜尋產品 | 都捲到對應詞條，標題在畫面內 |
| 公司地圖 → 台股篩選 → 公司 → 返回 | 台股 61 家、76 張卡片都有台股代號；返回後篩選不變，停在原卡片，位移 0 px |

所有頁面都沒有水平溢出。演練站沒有 4xx／5xx 或頁面錯誤；靜態版的 `/next/__next.next.__PAGE__.txt` 與 `/themes/__next.themes.__PAGE__.txt` 預先載入回 404，不影響閱讀。

維護者閱讀驗收：2026-12-25 通過。
