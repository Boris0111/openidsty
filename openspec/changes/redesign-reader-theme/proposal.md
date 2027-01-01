# Proposal

## Why

IndustryFlow 要併入 AI Compute Atlas 的硬體原理，成為「從硬體看到原理，再看到產品、供應鏈與公司」的單一平台，兩站目前的外觀卻完全不同。現有前端有兩套藍色與約 185 處寫死色碼，直接加新內容只會讓不一致擴大，因此先統一視覺，再搬內容。

## What Changes

- 讀者頁與維護頁改用 AI Compute Atlas 的配色、字體與圖解樣式，跟隨系統的深淺色設定。顏色全部集中在一份 tokens；移除元件與樣式表內的寫死色碼。
- 每種顏色有固定用途。六種類別色代表零件類別（運算、記憶體、互連、供電、散熱、結構與製造），並且一律附上文字。
- 頁首導覽改版：桌機單列，窄螢幕收成選單，觸控與鍵盤都能到達全部分區。
- 重做供應鏈、公司、題材、事件、產業地圖與維護頁的版型；內文、功能、網址與資料不變。
- 產業圖與研究關係圖改讀 tokens；關係類型以線型、箭頭與文字區分。
- 14 張 SVG 圖解換成 Atlas 配色，並各增加一份深色版，更新 `research-assets.yaml`。
- 字體改用 Inter（內文英數）、Space Grotesk（標題英數）與 Noto Sans TC（中文），全部自行託管。

`prototype/` 是可點的整體原型，用來在改程式前完成視覺驗收。它包含七個尺度的首頁，只為了讓維護者一次看到整併後的樣子；首頁本身由下一個 change 實作。

不在範圍：首頁換成七個尺度、產業地圖搬到 `/map`、`scale`／`part` 資料類型、原理與試算、Atlas 內容搬遷、站內的深淺色切換按鈕、更新公開網站。

## Capabilities

### New Capabilities

- `reader-appearance`：讀者頁的主題、色彩用途、字體、動態效果，以及圖解在深淺兩色下的可讀性。

### Modified Capabilities

- `industry-explorer`：新增主要分區在窄螢幕與鍵盤操作下的導覽要求；既有需求不變。

## Impact

- 前端：`frontend/app/` 三份樣式表與新增的 tokens 檔，`frontend/components/` 的 Shell、Network、ResearchNetwork、ResearchIllustrations、ResearchChain、Indicators 與各閱讀頁元件。
- 地圖：`industry-map/assets/*.svg`（14 張變成 28 張）、`industry-map/research-assets.yaml`，以及概念檔的圖解清單。研究文字與關係不變。
- 相依套件：新增三個字體套件（OFL-1.1），安裝前先徵得維護者同意。中文字體約 9 MB，會增加網站檔案總量。
- 測試：新增色碼掃描與深淺兩組對比檢查；既有離線與靜態 E2E 繼續適用。
- 文件：`docs/frontend.md`、`docs/research-navigation-design.md`、`docs/research-navigation.md`。
- 無 API、資料庫或快照格式變更。新圖解要等下一次研究發布才生效，部署與發布由維護者另行確認。
