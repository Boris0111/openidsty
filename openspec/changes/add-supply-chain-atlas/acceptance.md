# 合併前驗收紀錄

2026-12-24 於 `add-supply-chain-atlas` 的 worktree 執行，時間採 UTC。最終內容提交為 `34460a2734e95bca65cb77d4575238e858ba9f50`。

閱讀驗收後的介面修改提交為 `f4c0d88a40d4fe6562275bc5fdb963ef1ef409e6`，只改前端與規格文件，地圖內容與已發布版本不變；該版本的複查見「閱讀驗收回饋」。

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
- **演練站 E2E 的 2 個失敗是同一句斷言**（`research-content.spec.ts` 的桌機與手機各一次）：它預期雙鴻公司頁出現「出貨量、具名客戶與各產品收入都沒有揭露」。這句話在 `origin/main` 的 `industry-map/` 已不存在，本 change 也沒有改過這個測試檔，因此是既有的過時測試。該句之後的斷言沒有執行到。本 change 未修改它。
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

## 閱讀走查（6.3）

演練站與靜態版各以 1440px、390px 走完兩條路徑，共 68 項檢查通過，截圖 36 張存於 `.work/atlas-acceptance/`（未納入版本控制）。

| 路徑 | 檢查結果 |
| --- | --- |
| 總覽 → HBM → 產品 → 公司 → 返回 | 12 層、71 個產品；HBM 依序顯示白話解釋、定義、為什麼重要、觀察重點、代表公司；返回後詞條仍展開 |
| 公司地圖 → 台股篩選 → 公司 → 返回 | 台股 61 家、76 張卡片都有台股代號；返回後篩選不變，停在原卡片，位移 0 px |

- 所有頁面都沒有水平溢出。演練站沒有 4xx／5xx 或頁面錯誤；靜態版的 `/next/__next.next.__PAGE__.txt` 與 `/themes/__next.themes.__PAGE__.txt` 預先載入回 404，不影響閱讀。
- 從 HBM 產品頁返回總覽時，會回到離開前的捲動位置，也就是詞條下半部的「閱讀產品頁」附近，因此詞條標題可能在畫面上方之外。走查腳本第一版要求標題列在畫面內而失敗，改為檢查詞條本身在畫面內。

## 閱讀驗收回饋（7.1）

維護者要求公司標籤改成按鈕形式。所有代表公司清單改用同一種按鈕後，在 `f4c0d88` 複查：

| 檢查 | 結果 |
| --- | --- |
| 前端型別、build、離線 E2E | 通過，81 個 E2E 通過 |
| 演練部署 | `deploy-rehearsal`，140.1 秒，smoke 通過，受保護服務未變動 |
| 靜態版 | 以同一份快照重建（`--no-crawl`），未重跑逐頁瀏覽與 parity |
| 演練站與靜態版走查 | 68 項通過，沒有水平溢出 |
| 按鈕版面 | 詞條、產品頁、角色頁、公司地圖與產業地圖環節面板，在 1440px 與 390px 都沒有被截斷的按鈕 |
| 演練站唯讀 E2E | `research-navigation`、`research-cache` 共 6 個通過 |

維護者閱讀驗收：待確認。獨立產品頁是否保留，待維護者決定。
