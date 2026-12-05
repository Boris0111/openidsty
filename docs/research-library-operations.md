# 每日研究簡報的自動更新

本機 Prefect 依既有頻率更新官方來源。讀者從主要導覽的「每日簡報」開啟 `/research-briefs`，資料以已結束的台北日為截止。SEC 以申報 accession 核對，台股以 MOPS 歷史查詢連結及公司、發言時間和主旨定位。定位不足或有多個不同版本的候選先留在本機。資料頁區分來源缺口與本期公告數。

合併及部署新版本後，在正式部署目錄執行下列指令，依序驗證本機產物、Cloudflare 預覽、每日發布。

~~~powershell
.venv\Scripts\python.exe scripts\research_library_publish.py --mode prepare
.venv\Scripts\python.exe scripts\research_library_publish.py --mode preview
.\scripts\schedule_research_library.ps1 -DeploymentDirectory (Get-Location).Path -Publish
~~~

預覽與正式需要 Cloudflare Pages 專案範圍的 token。設定 CLOUDFLARE_ACCOUNT_ID 和 CLOUDFLARE_API_TOKEN，使用 Windows 排程執行使用者可讀的部署環境。新版方案沿用 industryflow Pages 專案和 research-preview 分支。第一次建置依 README 準備前端相依與 Playwright Chromium。

排程台灣時間 07:30 開始，每 30 分鐘復查。正式站同一天同一研究版成功後，後續輪次無需重發。重新開機後，排程在 Windows 使用者登入並啟動 Docker Desktop 後接續，從當前資料庫重算最近可查期間。這台主機目前採手動啟動 Docker Desktop。公開歷史最長 90 日，按月載入。本機狀態位於 .work/research-library。Cloudflare 驗證失敗時，發布器保留或回復上一個可讀版本。

## 隔離演練紀錄

以正式及公開第 5 版研究作為基準核對，另在獨立資料庫編譯此次候選版本。以正式站曾收錄的台股官方公告回放 1、3、7 日，分別產出 11、34、59 筆，篩選結果重跑一致。SEC 來源在本次回放顯示涵蓋缺口，申報格式及 CIK 核對另以測試樣本涵蓋。公開檔案只包含讀者所需的來源涵蓋提示，擷取時間和排除筆數限本機。

模擬部署測試涵蓋重跑去重、預覽失敗、正式驗證失敗與回退，以及中斷後確認已上線的部署。靜態快照同版比對 6,741 組、差異 0。桌機與手機實測研究正文與每日簡報。

## 正式上線後核對

以 `preview` 核對實際 Cloudflare 版本與公開入口後啟用 `-Publish`。觀察七個正常運作日的正式發布，另記錄一次 Docker 恢復後的補跑。來源端未保留的台股歷史可能有空窗，合併後演練要核對涵蓋提示及資料截止日。
