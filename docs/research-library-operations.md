# 每日研究簡報的自動更新

讀者從主要導覽的「每日簡報」開啟 `/research-briefs`。主畫面先讀近期「總體與政策」、「產業觀點」、「機構研究」，每則列原文日期、摘要與後續觀察。各類近期重點最多兩則，依各類最新一則的日期排列，可切換到月份索引。發布只納入已結束的台北日，重點卡片顯示原文日期。

Prefect 以既有來源佇列更新 Fed 聲明、NVIDIA 具名技術文章與 BIS 研究。Fed 只收取得明確目標利率區間的 FOMC 聲明。NVIDIA 與 BIS 以已支援的題型和原文事實組合產出摘要，題型外的文章不會自動補成研究判斷。IEA 報告以已核對的中文摘要加入 `data/research-brief-editorial.yaml`，因自動存取原文回應 403，未啟用擷取。來源中斷時，過往已取得的重點仍可閱讀。

公司公告可在獨立檢視查閱。SEC 以申報 accession 核對，台股以 MOPS 歷史查詢及公司、時間和主旨定位。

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

模擬部署測試涵蓋重跑去重、預覽失敗、正式驗證失敗與回退，以及中斷後確認已上線的部署。前一版靜態快照同版比對 6,741 組、差異 0。桌機與手機實測研究正文與每日簡報。

在隔離環境以 Prefect 的來源佇列同一路徑回放 Fed 聲明、NVIDIA 技術文章及 BIS 研究，Fed 重跑新增筆數為 0。與 IEA 編輯摘要合成後，公開預覽有 6 則研究重點與 59 筆公司公告。桌機及手機核對近期排序和月份切換，竄改為非登錄網址的重點被發布驗證拒絕。

## 正式上線後核對

以 `preview` 核對實際 Cloudflare 版本與公開入口後啟用 `-Publish`。觀察七個正常運作日的正式發布，另記錄一次 Docker 恢復後的補跑。來源端未保留的台股歷史可能有空窗，合併後演練要核對涵蓋提示及資料截止日。
