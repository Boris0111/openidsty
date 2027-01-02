# 驗收紀錄

2027-01-02，維護者的 Windows 主機，Next.js 16.4.3。程式版本 `4db1a92`。

## 1. 修正前

以合成快照建置 `48cb9b7`（尚未修正），執行 `navigation.spec.ts`，失敗並列出：

```
404 /next/__next.next.__PAGE__.txt
404 /themes/__next.themes.__PAGE__.txt
404 /events/__next.events.__PAGE__.txt
404 /companies/__next.companies.__PAGE__.txt
404 /themes/liquid-cooling/__next.themes.$d$id.__PAGE__.txt
```

公開網站有同樣的情形：`/events/__next.events.__PAGE__.txt` 與 `/next/__next.next.__PAGE__.txt` 回 404，`/events/__next.events/__PAGE__.txt` 回 200。

## 2. 修正後

| 檢查 | 結果 |
|---|---|
| 合成快照建置 | `out` 內沒有 `__next.*` 資料夾；7 個頁面檔都是瀏覽器要求的檔名 |
| 合成快照，全部靜態 E2E | 81 passed，含 `navigation.spec.ts` |
| 目前公開的研究版本 `57e7abab-a323-5197-8943-a8d04ea28334` 建置 | 沒有殘留資料夾；13 個頁面檔檔名正確 |
| 同一版本，全部靜態 E2E | 501 passed、35 skipped，含 `navigation.spec.ts` |
| `test:unit` | 27 passed（新增 3 項） |
| `typecheck`、`build` | 通過 |
| `test:e2e:offline` | 84 passed |

- 真實快照以 `--no-crawl` 建置後，另以 3 個 worker 執行同一套靜態測試，涵蓋範圍與 `build:static` 內建的逐頁瀏覽相同，只是縮短時間。合成快照專用的測試在真實快照上會略過。
- 四次建置的第一次執行都以 Next.js 的 `SecurityFatalError` 結束，重跑同一指令即完成。這是 16.4.3 既有的情形，預定由 `upgrade-nextjs-16-5-3` 處理，和這項修正無關。
- 部署腳本 `scripts/public_site.py` 以檔案清單與雜湊運作，沒有依賴這些檔名，不需要修改。

## 3. 未驗證

- 公開網站：尚未部署，目前仍會出現 404。
