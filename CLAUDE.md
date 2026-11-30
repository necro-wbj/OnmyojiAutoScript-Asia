# OnmyojiAutoScript-Asia 維護規則

本專案是 OAS（陸服）的亞服 fork，會定期從原庫同步。原庫使用者多、更新快，是穩定性的主要來源；我們的目標是**讓本地差異盡量小，讓同步盡量不產生衝突**。原庫不收亞服修正，所以不需要準備回饋 PR。

## 原庫

- 原庫：`nearaura/OnmyojiAutoScript`，本地 remote 名稱為 `upstream`，同步以 `upstream/dev` 為準。
  - 這是暫時的備份倉庫：`runhey` 的 GitHub 帳號於 2026-11-08 被停權，申訴成功後要改回 `runhey/OnmyojiAutoScript`。
  - 國內鏡像：`gitcode.com/OnmyojiAutoScript/OnmyojiAutoScript`、`gitee.com/runheng/OnmyojiAutoScript`。
- 本專案：`necro-wbj/OnmyojiAutoScript-Asia`（`origin`）。
- 修正任何問題前，先用 `check-upstream-fix` skill 查原庫是否已修過。

## 修改原則（減少合併衝突）

- 只改必要的地方：不要順手重構、改名、調整格式或搬動程式碼。
- 優先新增，少改既有內容：新增函式、分支或檔案，比改寫原有邏輯更不容易衝突。
- 亞服專屬差異（繁中 OCR 文字、介面座標、圖片素材等）優先用資源覆蓋或設定判斷處理，避免改共用邏輯。
- 陸服已有、亞服還沒上的功能：**不要刪除程式碼**，改用開關停用，或讓它偵測不到時自動跳過，等亞服上線再打開。

## Commit

- Commit 訊息用繁體中文，格式沿用 `fix(模組): 說明`。
