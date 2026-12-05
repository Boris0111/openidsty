# 研究圖書館的自動更新

本機 Prefect 依既有頻率更新官方來源。讀者由「研究圖書館」打開每日簡報，資料以已結束的台北日為截止。SEC 以申報 accession 核對，台股以 MOPS 歷史查詢連結及公司、發言時間和主旨定位。定位不足或有多個不同版本的候選先留在本機。資料頁區分來源缺口與本期公告數。

合併及部署新版本後，在正式部署目錄執行下列指令，依序驗證本機產物、Cloudflare 預覽、每日發布。

~~~powershell
.venv\Scripts\python.exe scripts\research_library_publish.py --mode prepare
.venv\Scripts\python.exe scripts\research_library_publish.py --mode preview
.\scripts\schedule_research_library.ps1 -DeploymentDirectory (Get-Location).Path -Publish
~~~

預覽與正式需要 Cloudflare Pages 專案範圍的 token。設定 CLOUDFLARE_ACCOUNT_ID 和 CLOUDFLARE_API_TOKEN，使用 Windows 排程執行使用者可讀的部署環境。新版方案沿用 industryflow Pages 專案和 research-preview 分支。第一次建置依 README 準備前端相依與 Playwright Chromium。

排程台灣時間 07:30 開始，每 30 分鐘復查。正式站同一天同一研究版成功後，後續輪次無需重發。關機時恢復下一次執行，從當前資料庫重算最近可查期間。公開歷史最長 90 日，按月載入。本機狀態位於 .work/research-library。Cloudflare 驗證失敗時，發布器保留或回復上一個可讀版本。

首批實機驗收記錄應涵蓋三次影子批次、七天正式發布、停機後恢復與來源空窗。來源端沒有保留的台股歷史須在涵蓋狀態明示。
