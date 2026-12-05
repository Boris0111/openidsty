# Proposal

## Why

研究頁需要讀者自行拼接欄位與原文。以 GPU、HBM 和整機櫃的可回查案例確立文章、讀表及公司入口。

## What Changes

新增研究圖書館，交付有引用的 GB300／Rubin 比較、產品及公司資料。正文優先、證據按需展開，結構化維護缺口留在管理端。

## Capabilities

### New Capabilities

- `editorial-research-library` 提供交付可直接閱讀的 AI 機櫃研究。

### Modified Capabilities

沿用現有基準規格。

## Impact

沿用 research-v1 Markdown 與 evidence、offerings、relations。以既有 /api/v2/research 以及快照目錄載入專題，沿 /next 既有公司、產品與供應鏈 URL 閱讀。清單使用摘要，專題正文以 Markdown 呈現比較表。公開快照與本機共用呈現。
