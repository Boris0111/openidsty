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
