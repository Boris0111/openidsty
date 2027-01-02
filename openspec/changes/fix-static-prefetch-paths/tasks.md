# Tasks

## 1. 修正與自動檢查

- [ ] 1.1 新增靜態 E2E `frontend/tests/static/navigation.spec.ts`：從首頁以連結走過供應鏈、公司、題材、題材詳情與事件，同一網站的回應不得有 4xx／5xx。驗證：在修正前的 Windows 建置上執行會失敗，失敗訊息列出 `__next.….__PAGE__.txt` 的網址；輸出摘要記入 `acceptance.md`。
- [ ] 1.2 新增 `frontend/scripts/segment-files.mjs` 並由 `build-static.mjs` 在外洩掃描前呼叫；新增單元測試並列入 `test:unit`。驗證：單元測試涵蓋一般路徑、根路徑、動態路徑（`$d$id`）、檔名已正確時不變動、不明副檔名與目標已存在時失敗；`npm run test:unit` 全部通過。
- [ ] 1.3 在 `docs/public-snapshot.md` 的建置步驟補上檔名處理與移除條件。驗證：內容與程式行為一致。

## 2. 整合驗證

- [ ] 2.1 以合成快照重新建置並執行全部靜態 E2E。驗證：`out` 內沒有 `__next.*` 資料夾；1.1 的測試通過，其餘靜態測試維持通過。
- [ ] 2.2 以真實研究快照執行 `npm run build:static`（含全部靜態 E2E），再執行 `snapshot-parity` 以外的既有檢查：`typecheck`、`build`、`test:e2e:offline`。驗證：全部通過，結果記入 `acceptance.md`。
- [ ] 2.3 push branch 並開 PR。驗證：CI（Linux）全部通過，證明檔名本來就正確的平台不受影響。

## Workflow follow-up

- 這項修正不改變畫面與內容，不需要演練環境部署或閱讀驗收。
- tasks 全部勾完後在本 branch archive 並 push；branch 包含最新的 `origin/main` 且 CI 通過後才 merge。
- merge 後不主動部署公開網站；下次經維護者同意公開新建置時生效。
