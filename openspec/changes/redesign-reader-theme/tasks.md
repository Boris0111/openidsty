# Tasks

## 1. 視覺驗收

- [ ] 1.1 維護者在桌機與手機寬度看過 `prototype/` 產生的原型，確認首頁、供應鏈、公司頁與長文頁的方向。深淺兩種模式都要看過。將決定與修改要求記入本 change 的 `acceptance.md`；未通過前不改現有前端。
- [x] 1.2 依驗收意見更新原型、design 的 tokens 與規則，重新執行 `openspec validate redesign-reader-theme --strict`。

## 2. Tokens 與字體

- [x] 2.1 改版前先以 1440px 與 390px 保存主要頁面的截圖與功能清單，列入 `acceptance.md`，作為改版後逐項對照的依據。
- [x] 2.2 新增 `frontend/app/tokens.css`，以 `prefers-color-scheme` 寫深淺兩組值，將 `globals.css`、`research.css` 與 `admin.css` 的色碼全部改為 tokens，移除兩套舊變數。新增色碼掃描與深淺兩組 tokens 對比測試並納入 CI，確認加入一個寫死色碼時測試失敗。
- [x] 2.3 取得維護者同意後加入固定版本的 Inter、Space Grotesk 與 Noto Sans TC，英數只載入 latin 子集，並附上授權文字。以靜態 E2E 驗證沒有外部字體請求、字體失敗時版面正常；以真實長文頁記錄首次載入的字體下載量，若過大則中文改用系統字體，並記錄決定。
- [x] 2.4 更新 `docs/frontend.md` 的配色與字體段落，說明 tokens 的用途與新增顏色的規則。

## 3. 導覽與版型

- [x] 3.1 重做 `Shell.tsx` 的頁首、搜尋與窄螢幕選單。以離線 E2E 驗證 390px 可到達全部分區、Escape 後焦點返回、44px 觸控目標、目前分區標示，並以七個項目的情況檢查版面。
- [x] 3.2 改版供應鏈總覽、單一供應鏈、角色與公司頁。既有離線 E2E 全部通過，並新增長文字級、對比與 390px 溢出檢查。
- [x] 3.3 改版題材、事件、指標、收藏與錯誤頁，包含空資料、載入中與讀取失敗狀態。以離線 E2E 在深淺兩色下驗證各狀態有文字說明，且沒有改版前配色的殘塊。
- [x] 3.4 確認維護頁換色後在深淺兩色下仍可編輯、比較與發布，不調整流程。以現有維護頁測試及截圖驗證。
- [x] 3.5 加入減少動態效果的處理，並以 Playwright 的 `reducedMotion` 驗證展開、選單與跳層。更新 `docs/research-navigation-design.md` 與 `docs/research-navigation.md` 的外觀描述。

## 4. 關係圖與圖解

- [x] 4.1 新增 `frontend/lib/theme.ts`，讓 `Network.tsx`、`ResearchNetwork.tsx` 與 `Indicators.tsx` 讀取 tokens，並在系統切換深淺時更新顏色。驗證切換後選取與縮放不變、返回行為不變，且灰階截圖可分辨全部關係類型（包含目前線型相同的分類與競爭）。
- [x] 4.2 將 14 張 SVG 換成 Atlas 配色，依固定對照表產生 `-dark` 深色版，更新 `research-assets.yaml` 與概念檔的圖解清單。保留冷熱色並確認圖內有文字標示。執行地圖驗證，並以測試檢查深淺兩份除顏色外相同、各自帶底色、文字對比足夠。
- [x] 4.3 更新 `ResearchIllustrations.tsx` 與 `ResearchChain.tsx`，以 `<picture>` 依螢幕寬度與深淺選擇圖解。以離線 E2E 驗證四種組合各只顯示一張圖，且沒有深色版的舊研究仍顯示原圖。

## 5. 合併前整合驗收

- [x] 5.1 執行地圖驗證、validator 測試、後端測試、前端型別、unit、build、離線 E2E、靜態 build 與靜態 E2E，將指令與結果記入 `acceptance.md`。
- [ ] 5.2 以 `scripts/research_drill.py` 在演練環境部署並發布新圖解，匯出快照，確認發布前版本仍可閱讀。記錄 commit、release ID 與 smoke 結果。
- [ ] 5.3 在演練環境與靜態版以 1440px、390px 及 200% 縮放走查「供應鏈 → HBM → 公司 → 返回」與「產業地圖 → 題材 → 事件 → 返回」，再只用鍵盤、減少動態效果與深色模式各走一次。依 2.1 的清單逐項對照功能。
- [ ] 5.4 維護者以桌機與實體手機完成閱讀驗收，結果與未驗證的裝置記入 `acceptance.md`。

## Workflow follow-up

- 全部任務完成後在本 branch 執行 archive、同步主 specs，再 push 並開 PR 交維護者 merge。
- 合併後不更新公開網站；整併全部完成後才一次公開，屆時另行徵得同意。
- 部署正式服務與發布研究版本由維護者另行確認。先部署前端，再發布含深色版圖解的研究；順序不可對調。
- 下一個 change：`add-hardware-scales`。
