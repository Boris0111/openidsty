# 合併前驗收紀錄

2026-12-25 於 `publish-public-events` 的 worktree 執行。實作提交為 `f197d91e967dbba716e54c8d69cb6660f61e020a`。

## 自動檢查（5.1）

| 檢查 | 指令 | 結果 |
| --- | --- | --- |
| 地圖驗證 | `python scripts/validate_map.py` | 通過 |
| Validator 測試 | `python tests/run_validator_tests.py` | 通過：1 個合法基準（2 種模式）、66 類失敗案例 |
| 根目錄測試 | `python -m unittest discover -s tests -p "test_*.py"` | 355 個通過 |
| 後端離線測試 | `python -m pytest tests -q`（`backend/`） | 349 個通過、120 個略過、**1 個失敗**，見下方說明 |
| 前端型別 | `npm run typecheck` | 通過 |
| 前端單元測試 | `npm run test:unit` | 24 個通過 |
| 正式版建置 | `npm run build` | 第二次通過，見下方說明 |
| 離線 E2E | `npm run test:e2e:offline` | 84 個通過 |
| 靜態建置 | `npm run build:static -- --snapshot .static-fixture/00000000-0000-4000-8000-000000000001 --no-crawl` | 第二次通過，見下方說明 |
| 靜態 E2E | `npm run test:e2e:static` | 76 個通過 |

說明：

- **執行版本**：根目錄測試與前端檢查在 `f197d91` 執行。後端測試在提交前的工作目錄執行，之後 `backend/` 與 `data/` 沒有再修改。
- **後端唯一的失敗與本 change 無關，原因是 Windows 的路徑長度限制。** 失敗的是 `test_research_documents.py::test_managed_git_does_not_touch_development_index_or_allow_schema_edits`。它把整個 repo checkout 到 pytest 的暫存目錄，`openspec/changes/archive/` 的長路徑在那裡超過上限，Git 回報 `Filename too long`。這個測試與 `backend/app/research_git.py` 都和 `origin/main` 相同。在 `f197d91` 以 `--basetemp C:/Users/User/.pt` 縮短暫存路徑後單獨重跑，通過。
- **120 個略過**的測試大多需要隔離的 PostgreSQL，由 `pg-check` 在演練資料庫執行，結果見 5.2。
- **兩種建置的第一次都以 exit 1 結束**，因為 Next.js 會先中止一次來顯示安全性公告；不改任何檔案重跑即通過。`npm audit --omit=dev` 確認 16.4.3 在 7 則 moderate 公告的範圍內（`<=16.4.4`），沒有 high 或 critical。公告都屬於伺服器端功能，公開網站是靜態檔案，沒有 Next.js 伺服器；前端程式也沒有使用 `use cache`、`unstable_cache`、Edge runtime 或 `next/image`。本 change 沒有升級 Next.js，升級另行處理。

## 演練部署與事件檔（5.2）

演練環境先以 `research_drill.py down` 清空（維護者同意），再還原最新備份並部署本 branch。

| 項目 | 結果 |
| --- | --- |
| 部署提交 | `0148a18a917ba01ef936497ce8dab6853f71b839` |
| 還原 | 備份 `20261224T234755Z`，基準提交 `d5e76dc7559f469b118f0e445d85b4b92e0053fe`；161.2 秒，檢查全部通過，正式服務不變 |
| 部署 | 129.4 秒；Alembic 0018 → 0018，沒有遷移。只有 `public.sources` 的內容改變（356 → 356 列），其餘 51 張表不變；題材版本 7 → 7；6 項 smoke 通過，正式服務不變 |
| 快照 | release `57e7abab-a323-5197-8943-a8d04ea28334`，2026-12-24T23:07:50Z 發布；135 家公司、71 項產品、7 個題材、12 個應用、67 個角色、17 個環節、246 份文件、14 個圖檔 |
| 靜態建置 | 第一次因 Next.js 安全性公告以 exit 1 結束（同 5.1），第二次通過；逐頁檢查 500 個通過、31 個略過（只適用於合成快照的測試），共 899 秒 |
| 事件檔 | 2026-12-25T11:51:40Z 匯出，匯出 5.4 秒，整個指令 20.1 秒；310,619 bytes |
| 則數 | 官方與報導 531 則，傳聞觀察 23 則 |
| 被略過的來源 | `tpca-news` 1 則、`tpex-announcements` 6 則、`twse-announcements` 19 則，都是尚未核准的來源 |
| 事件更新時間 | 2026-12-24T23:08:50Z |
| `pg-check --suite all` | 182 個通過、3 個略過，651.4 秒；正式服務不變 |

抽查 10 則（官方與報導 6 則、傳聞觀察 4 則，涵蓋 5 個核准來源），以獨立的 SQL 對照演練資料庫。標題、日期與精度、原文網址、分類與所屬分頁全部一致：

| # | 分頁 | 來源 | 日期 | 標題 | 分類數 | 結果 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 官方與報導 | 科技新報半導體公開文章 | 2026-11-28 | Google 攜手聯發科推進新 TPU 客製化 HBM5 基礎晶片，韓國憂心主導 | 2 | 一致 |
| 2 | 官方與報導 | 科技新報零組件公開文章 | 2026-11-03 | ASIC 液冷商機爆發，外資齊升奇鋐、雙鴻目標價 | 6 | 一致 |
| 3 | 官方與報導 | Semiconductor Engineering 公開文章 | 2026-12-11 | From Polygons Back To Geometry: Completing The Silicon Photonics Verification Flow | 3 | 一致 |
| 4 | 官方與報導 | 科技新報伺服器公開文章 | 2026-11-27 | AI 投資熱翻天 澳洲企業資本支出創 15 年最強 | 1 | 一致 |
| 5 | 官方與報導 | 科技新報能源公開文章 | 2026-10-27 | 半導體用電翻倍、電力需求攀升！台電啟動十年供電布局 | 1 | 一致 |
| 6 | 官方與報導 | 科技新報半導體公開文章 | 2026-11-27 | 矽光子、CPO 聚焦量產落地！台灣首屆矽光子應用展明年四月登場 | 2 | 一致 |
| 7 | 傳聞觀察 | 科技新報半導體公開文章 | 2026-12-09 | SK 海力士傳重塑下代 HBM 架構，擬在基底裸晶塞入 AI 運算 | 3 | 一致 |
| 8 | 傳聞觀察 | 科技新報半導體公開文章 | 2026-12-03 | 傳 Terafab 砸 400 億美元購 ASML EUV，英特爾成新備援選擇 | 3 | 一致 |
| 9 | 傳聞觀察 | 科技新報伺服器公開文章 | 2026-12-14 | 黃仁勳推薦下收購 SkyVault，軟銀憂與黃樂有關又急售 | 1 | 一致 |
| 10 | 傳聞觀察 | 科技新報零組件公開文章 | 2026-11-13 | 傳獲三星青睞 AI 散熱廠 Modine 盤後暴漲近 27% | 2 | 一致 |

演練只用本機的替身，沒有連到 Cloudflare，也沒有更新公開網站。

## 停用演練（5.3）

以 5.2 的網站依序執行，每一步都由腳本核對產生的事件檔：

| 步驟 | 指令 | 結果 |
| --- | --- | --- |
| 停用單一來源 | `public-events --disable semiengineering` | 成功。531 → 467 則，只少了 Semiconductor Engineering 的 64 則；傳聞觀察仍為 23 則，事件更新時間不變 |
| 底稿的檔案被改動 | 修改 `index.html` 後 `--disable technews-energy` | 拒絕（exit 1），指出「內容不同 index.html」；網站內容沒有改變 |
| 底稿多出檔案 | 加入 `extra.txt` 後 `--disable technews-energy` | 拒絕（exit 1），指出「多出 extra.txt」；網站內容沒有改變 |
| 容器停止時停用 | 停止演練的 web、api、db 後 `--disable technews-server` | 成功，剩 388 則與 21 則。前兩次被拒絕的 `technews-energy` 已記在停用清單，這次一併移除 |
| 容器停止時全部停用 | `--disable all` | 成功。兩組都是 0 則、標示暫停提供，檔案 148 bytes |

- 被拒絕的停用要求仍會保留在停用清單，底稿恢復後的下一次更新就會生效。
- 演練時發現 `docs/research-deployment.md` 的範例使用不存在的來源代號 `technews`，已改為 `semiengineering`，並加上測試確認文件中的代號存在。科技新報有 4 個代號，下架時要全部停用，已寫入 `docs/public-snapshot.md`。
