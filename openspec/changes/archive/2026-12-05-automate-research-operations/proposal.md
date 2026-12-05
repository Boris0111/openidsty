# Proposal

## Why

來源抓取與研究發布有持久作業，定期簡報與公開部署仍需人工串接。把已核對的官方事件獨立成每日資料，可讓來源更新和研究版本各自依所需頻率發布。

## What Changes

用可回查的官方事件生成每日簡報，分開每日資料及結構版。對小量候選和來源缺口提供監測，部署可重試與回退。

## Capabilities

### New Capabilities

- `automated-research-operations` 提供自動擷取後續研究與公開發布。

### Modified Capabilities

- `public-research-snapshot` 在維護者啟用後允許排程公開驗證與發布，並可附加經驗證的官方每日簡報。

## Impact

沿用 Prefect 來源 refresh 與本機 Windows 部署，歷史檢查按來源能力與日期進行。使用單一持久 publisher，分離生成、預覽與上線，以內容識別碼和正式站探測處理冪等及不明部署結果。Cloudflare 憑證只由部署目錄取得。出處無法定位的事件先留在本機。
