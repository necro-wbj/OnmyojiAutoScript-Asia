<div align="center">

# OnmyojiAutoScript-Asia (OASA)

## 由 OAS（陸服）分支並適配為 **亞洲服** 版本  
> 搬運 & 持續完善中，歡迎一同建設

<br>

<div>
 <img alt="python" src="https://img.shields.io/badge/python-3.10-%233776AB?logo=python">
</div>
<div>
 <img alt="platform" src="https://img.shields.io/badge/platform-Windows-blueviolet">
</div>
<div>
 <img alt="license" src="https://img.shields.io/github/license/necro-wbj/OnmyojiAutoScript-Asia">
 <img alt="GitHub repo size" src="https://img.shields.io/github/repo-size/necro-wbj/OnmyojiAutoScript-Asia">
 <img alt="GitHub all releases" src="https://img.shields.io/github/downloads/necro-wbj/OnmyojiAutoScript-Asia/total">
 <img alt="stars" src="https://img.shields.io/github/stars/necro-wbj/OnmyojiAutoScript-Asia?style=social">
</div>

<br>

陰陽師自動化腳本（亞洲服）  
一鍵託管，解放雙手

#### 主庫: [https://github.com/necro-wbj/OnmyojiAutoScript-Asia](https://github.com/necro-wbj/OnmyojiAutoScript-Asia)

</div>

> 陰陽師已步入生命週期後期。請把重複日常交給 **OASA**，把時間留給更重要的事。

---

## 為何有 OASA？
- 本專案以 **OAS（[OnmyojiAutoScript](https://github.com/nearaura/OnmyojiAutoScript), 陸服）** 為上游，針對 **亞洲服** 的界面、文本與活動節奏做適配與調整。
- 若你來自上游，基本用法與文檔一致；如遇亞洲服特有差異，請先看本文的「差異與限制」。

---

## 功能 Features
- **日常任務**：懸賞封印、小貓咪、小雜簽到、金幣妖怪、年獸、花合戰、地鬼、封魔、御魂整理  
- **每週相關**：真蛇、秘聞競速、神秘商店、搜刮商店、鬥技、每週小雜事  
- **陰陽寮**：結界上卡、結界蹭卡、結界突破、寮突破、狩獵戰、集體任務、道館  
- **御魂副本**：八岐大蛇、業原火、日輪之城、永生之海、六道之門  
- **肝帝專屬**：探索、契靈、禦靈、覺醒副本、石距、百鬼夜行  
- **限時活動**：每期爬塔、超鬼王、對弈競猜、花車巡遊、智力答案

### 顯著特點
- **全部任務**：盡可能覆蓋常見玩法，一條龍釋放雙手（有坑就挖，有餅就畫 🤝）  
- **無縫銜接**：時間管理與任務排程優化，寄養/任務無縫切換  
- **裝飾可選**：支援自訂庭院與主題，[詳細說明](https://github.com/runhey/OnmyojiAutoScript/issues/180)  
- **百鬼夜行**：AI 智慧撒豆，模型含全部式神，[效果展示](https://runhey.github.io/OnmyojiAutoScript-website/docs/user-manual/hyakkiyakou)

---

## 與上游（陸服 OAS）的差異與限制
> 本段會隨適配進度持續更新

- **文字/資產適配**：亞洲服界面文案、資源命名與陸服略有不同，已逐步覆蓋；如遇識別不到或跳轉錯誤，請附截圖回報。  
- **活動節奏**：亞洲服活動檔期常與陸服不同，限時活動支援以「當期實測」為準。  
- **預設配置**：預設伺服區與語系以亞洲服為主；如需跑陸服請回上游。  
- **探索繪卷模式**：探索結束時，突破票數達到設定門檻會立即將個人突破排入待執行任務，忽略個人突破的固定執行時間；未達門檻或未啟用繪卷模式時，維持原排程。
- **尚待完善**：少量低頻功能仍在比對修正中，歡迎提交 PR/Issue 協力完善。

### 🛠 實現邏輯的調整與優化（摘錄）
> 為了更貼合亞洲服行為與文本差異，**本分支對部分實現邏輯做了修改與優化**（以實際程式碼為準）：
- **畫面識別**：針對亞洲服界面元素重新訓練與多語系字串映射，並優化模板匹配/閾值策略以提高穩定度。  
- **點擊流程**：新增關鍵步驟的容錯與重試邏輯（超時/誤跳轉自動回復），減少卡死。  
- **日誌與診斷**：細化執行結果碼與錯誤訊息，便於快速回報與定位問題。  

> 若你有更佳的策略（例如某副本的更穩流程/更快判斷），歡迎 PR 以具體改動為準確依據。

### 近期更新（2026-12-07）
- **庭院外觀（Costume）**：依實機截圖重做亞服庭院外觀模板（探索／召喚／町中／寵物屋燈籠與標示），並補上外觀 14、15、16 的選項與模板（取自上游）。
  - 實機逐一點擊（町中、探索、召喚、寵物屋）通過：預設、1 織夢蓮庭、2 瓊夜淬光、7 盛夏幽庭、9 緣結之庭、10 望月幽庭。
  - 已知問題：4 水墨世界、5 楓色秋庭的寵物屋入口仍點不到，其餘三個入口正常。
  - 尚未實機點擊驗證：11 冶武兵道、13 雲景閬苑、15 茨心樂園、16 狐棲歸處（離線截圖比對皆過門檻）。
  - 沒有的外觀（3、6、8、12、14、17）沿用上游模板，未實測；17 為上游 GIF 多幀模板，本分支尚無對應機制。

### 近期更新（2026-06-14）
- **RichMan 商城穩定性**：調整多個商店入口、側欄切頁、商品模板 ROI 與 OCR 區域，降低誤判與重複點擊。
- **Scales / Medal 資產同步**：補齊首領御魂新模板命名與對應資產，並同步 medal 檢查框範圍。
- **購買容錯**：`buy_one` 增加連點保底退出邏輯，避免特殊情況下長時間卡在購買確認流程。
- **OCR 兼容性**：數量解析補充繁簡字處理（萬/亿）與無數字場景防護，降低 OCR 異常中斷風險。
- **任務可觀測性**：多個商城流程加入關鍵階段日誌，便於定位卡點與回歸驗證。

---

- [Alas](https://github.com/LmeSzinc/AzurLaneAutoScript): 碧蓝航线的自动化脚本
- [SRC](https://github.com/LmeSzinc/StarRailCopilot): 星铁速溶茶，崩坏：星穹铁道脚本，基于下一代Alas框架。
- [OASX](https://github.com/runhey/OASX): 同 OAS 对接的全平台 GUI
- [NikkeAutoScript](https://github.com/megumiss/NIKKEAutoScript): 胜利女神：NIKKE 自动日常脚本
- [AAS](https://github.com/TheFunny/ArisuAutoSweeper): 蔚蓝档案自动化脚本
- [MAA](https://github.com/MaaAssistantArknights/MaaAssistantArknights): 明日方舟小助手，全日常一键长草
- [FGO-py](https://github.com/hgjazhgj/FGO-py): 全自动免配置跨平台开箱即用的Fate/Grand Order助手
- [OAS-website](https://github.com/runhey/OnmyojiAutoScript-website): OAS 的文档网站，使用 [docusaurus](https://docusaurus.io/) 构建
- [ppocr-onnx](https://github.com/triwinds/ppocr-onnx): OCR 库，基于 onnxruntime 和 PaddleOCR
- [gurs](https://github.com/2833844911/gurs): 基于赛贝尔曲线模拟滑动轨迹, 引入其轨迹模拟人手滑动

## 安裝 Installation
> **環境需求**：Windows、Python **3.10**（或相容 3.10.x）

- 📖 [學會提問](https://runhey.github.io/OnmyojiAutoScript-website/docs/user-manual/scientific-question)：**必看**  
- 🚀 [使用手冊](https://runhey.github.io/OnmyojiAutoScript-website/docs/user-manual/getting-started)：完整入門  
- 🧩 [安裝教學](https://runhey.github.io/OnmyojiAutoScript-website/docs/user-manual/installation)：保母式步驟  
- 🛠️ [開發文件](https://runhey.github.io/OnmyojiAutoScript-website/docs/development/preamble)：入門開發與架構概覽  

> **提示**：文檔以上游為主，但步驟一致。

---

## 回報問題 / 參與貢獻
- 提 Issue 前請先閱讀「學會提問」，並附上：**版本、日誌、螢幕截圖/錄影、可重現步驟**。  
- 問題與需求請在 **Issues**；修正/功能請送 **PR**（小步提交、附測試/截圖更佳）。  
- 歡迎補充 **亞洲服專屬資產**（圖片模板、字串映射、活動流程）。

---

## 許可證 LICENSE
本專案以 **GNU General Public License v3.0** 發佈。

---

## 聲明 Announcement
本軟體開源、免費，僅供學習交流使用。開發者團隊擁有本專案的最終解釋權。使用本軟體產生的所有問題與本專案與開發者團隊無關。  
OASA is a free open source software. **If you paid for OASA from any channel, please refund.**  
OASA 是免費開源軟體，**若你在任何管道付費購買，請立即退款**。

---

## 關於 Alas（上游框架）
OAS 基於碧藍航線腳本 [AzurLaneAutoScript](https://github.com/LmeSzinc/AzurLaneAutoScript)（簡稱 **Alas**）開發，並參考星穹鐵道腳本 [StarRailCopilot](https://github.com/LmeSzinc/StarRailCopilot) 的經驗；在其基礎上進行了：  
- **設計重構**：前後端解耦，架構更通用、維護擴充更容易  
- **全新 GUI**：採用 [Flutter](https://flutter.dev) 構建全平台界面  
- **OCR 升級**：採用 [ppocr-onnx](https://github.com/triwinds/ppocr-onnx)，精度與效能兼顧  
- **資產管理**：建立新的 Assets 系統以管理圖片/文字/點擊等資源  
- **設定檔 pydantic 化**：用 [pydantic](https://github.com/pydantic/pydantic) 更優雅地管理配置

---

## 相關項目 Relative Repositories
- [OAS（陸服版）](https://github.com/nearaura/OnmyojiAutoScript)：陰陽師陸服自動化腳本（原庫備份倉庫，本專案同步來源）  
- [Alas](https://github.com/LmeSzinc/AzurLaneAutoScript)：碧藍航線自動化腳本  
- [SRC](https://github.com/LmeSzinc/StarRailCopilot)：星穹鐵道腳本（下一代 Alas 框架）  
- [OASX](https://github.com/runhey/OASX)：與 OAS 對接的全平台 GUI  
- [NikkeAutoScript](https://github.com/takagisanmie/NIKKEAutoScript)：勝利女神：NIKKE 自動日常腳本  
- [AAS](https://github.com/TheFunny/ArisuAutoSweeper)：蔚藍檔案自動化腳本  
- [MAA](https://github.com/MaaAssistantArknights/MaaAssistantArknights)：明日方舟小助手  
- [FGO-py](https://github.com/hgjazhgj/FGO-py)：Fate/Grand Order 助手  
- [OAS-website](https://github.com/runhey/OnmyojiAutoScript-website)：OAS 文檔網站（[Docusaurus](https://docusaurus.io/)）  
- [ppocr-onnx](https://github.com/triwinds/ppocr-onnx)：基於 onnxruntime 與 PaddleOCR 的 OCR  
- [gurs](https://github.com/2833844911/gurs)：基於貝賽爾曲線的滑動軌跡模擬

> 相較其他遊戲社群，陰陽師玩家對腳本排斥度較高。無論你是否喜歡 OASA，請**勿在公開網路宣傳**，以保護專案與開發者。

---

### 社群
Discord：<https://discord.gg/zNRdjZNmzZ>

---

## 任務狀態總覽 Task Status

> 最後更新：2026-12-07  
> PASS 正常可用　PENDING 部分可用 / 待驗證　FAIL 已知問題 / 不可用  
> 日期以近期實機排程日誌為準

### 日常任务

| 任务名称 | 状态 | 说明 / 正常执行时间 |
|---|---|---|
| DailyTrifles（每日琐事） | PASS | 2026/12/06 PASS |
| AreaBoss（地域鬼王） | PASS | 2026/12/06 PASS |
| GoldYoukai（金币妖怪） | PENDING | 待验证 |
| ExperienceYoukai（经验妖怪） | PENDING | 待验证 |
| Nian（年兽） | PENDING | 待验证 |
| TalismanPass（花合战） | PASS | 2026/12/06 PASS |
| DemonEncounter（逢魔之时） | PASS | 2026/12/06 PASS |
| Pets（小猫咪） | PENDING | 待验证 |
| SoulsTidy（御魂整理） | PASS | 2026/06/14 PASS |
| Delegation（式神委派） | PENDING | 待验证 |
| WantedQuests（悬赏封印） | PASS | 2026/12/06 PASS |
| Tako（石距） | PENDING | 待验证 |

### 御魂副本

| 任务名称 | 状态 | 说明 / 正常执行时间 |
|---|---|---|
| Orochi（八岐大蛇） | PASS | 2026/12/06 PASS |
| Sougenbi（业原火） | PENDING | 待验证 |
| FallenSun（日轮之陨） | PENDING | 待验证 |
| EternitySea（永生之海） | PASS | 2026/12/04 PASS |
| SixRealms（六道之门） | PENDING | 待验证 |

### 肝帝专属

| 任务名称 | 状态 | 说明 / 正常执行时间 |
|---|---|---|
| BondlingFairyland（契灵之境） | PENDING | 待验证 |
| EvoZone（觉醒副本） | PENDING | 待验证 |
| GoryouRealm（御灵之境） | PENDING | 待验证 |
| Exploration（探索） | PENDING | 待验证 |
| Hyakkiyakou（百鬼夜行） | PASS | 2026/12/06 PASS |
| HeroTest（英杰试炼） | PENDING | 待验证 |
| FindJade（寻找协作任务） | PENDING | 待验证 |
| MemoryScrolls（绘卷） | PENDING | 待验证 |

### 阴阳寮

| 任务名称 | 状态 | 说明 / 正常执行时间 |
|---|---|---|
| KekkaiUtilize（结界蹭卡） | PASS | 2026/12/07 PASS |
| KekkaiActivation（结界挂卡） | PASS | 2026/12/07 PASS |
| RealmRaid（个人突破） | PASS | 2026/12/06 PASS |
| RyouToppa（寮突破） | PASS | 2026/12/07 PASS |
| Dokan（道馆） | PENDING | 待验证 |
| CollectiveMissions（集体任务） | PENDING | 待验证 |
| Hunt（狩猎战） | PASS | 2026/12/06 PASS |
| AbyssShadows（狭间暗域） | PENDING | 待验证 |
| GuildBanquet（寮宴会） | PASS | 2026/12/06 PASS |
| DemonRetreat（首领退治） | PENDING | 待验证 |

### 每周任务

| 任务名称 | 状态 | 说明 / 正常执行时间 |
|---|---|---|
| TrueOrochi（真八岐大蛇） | PASS | 2026/12/06 PASS |
| RichMan（大富翁） | PASS | 2026/12/07 PASS |
| Secret（秘闻副本） | PASS | 2026/12/03 PASS |
| WeeklyTrifles（每周琐事） | PASS | 2026/12/06 PASS |
| MysteryShop（神秘商店） | PENDING | 待验证 |
| Duel（斗技） | PASS | 2026/12/05 PASS |

### 限时活动

| 任务名称 | 状态 | 说明 / 正常执行时间 |
|---|---|---|
| ActivityShikigami（当期爬塔） | PENDING | 待验证 |
| MetaDemon（超鬼王） | PENDING | 待验证 |
| FrogBoss（对弈竞猜） | PENDING | 待验证 |
| FloatParade（花车巡游） | PENDING | 待验证 |
| Quiz（智力竞赛） | PENDING | 待验证 |
| KittyShop（猫咪铺子） | PENDING | 待验证 |
| DyeTrials（灵染试炼） | PENDING | 待验证 |
