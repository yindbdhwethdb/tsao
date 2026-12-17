# 篆 · 草 — 篆書／草書字型全漢字成對展示

左**篆**、右**草**：把兩個字型的全部漢字（聯集）依**倉頡碼字母順序**平鋪於一頁，
每字成對展示篆體與草書字形。釋出於 GitHub Pages。

本專案 fork 自 [sujmao/tsao](https://github.com/sujmao/tsao)（草書單字型版，
https://sujmao.github.io/tsao/），在其頁面與資料基礎上加入篆體字型成對展示。

## 這是什麼

- 左（篆）：**崇羲篆體**（Chong Xi Small Seal，`chongxi_seal.otf`），王心怡書寫，
  謝清俊、莊德明、季旭昇參與製作，中央研究院小學堂發布，小篆字形以《說文解字》為依據。
  授權 **CC BY-ND 3.0 TW 及其後版本**；本專案按原樣提供字型檔，
  **未轉檔、未子集化、未作任何修改**。來源：https://xiaoxue.iis.sinica.edu.tw/chongxi/
- 右（草）：**草書**（草书.ttf／caoshu.woff2），由字體吧（百度貼吧）網友 **mikhailcai**
  製作，模仿**孫過庭**狂草書風，作者已**放棄版權**、可免費商用（來源整理見下）。
- 碼錶：**倉頡五代單字碼表**（cangjie5.dict.yaml，GPL），作為排序依據。
- 字集：兩字型漢字**聯集 19,234 字**（兩者皆收 9,552 字；
  僅篆體收 2,051 字；僅草書收 7,631 字）。
  某字型未收該字時，該側顯示「—」，不以系統字型冒充。
- 展示方式：單一靜態 HTML，每字左篆右草成對呈現，下方以字母標註倉頡碼；
  無自訂搜尋，直接使用瀏覽器內建 Ctrl+F。**預設只顯示兩字型皆收的
  9,552 字**；頁首開關（Show all characters）開啟後顯示全部聯集
  19,234 字（含僅篆 2,051、僅草 7,631），
  分節計數隨之更新，狀態可分享（`?all=1`）。關閉時單字型字以
  `hidden="until-found"` 隱藏，Ctrl+F 仍可找到並自動開啟開關。
- 載入體驗（Modern Web Guidance 原則）：**不遮罩阻擋**——`<head>` 內即以
  高優先級 `fetch()` 並行下載兩字型（篆體原檔約 20.8 MB + 草書 woff2
  約 2.2 MB，合計約 23.1 MB），頁面先以淡色
  兜底字形呈現、可瀏覽可搜尋，頂部進度條與左下進度膠囊顯示真實進度
  （MB／百分比／預估秒數），各字型到達即以 CSS Font Loading API 揭示該側字形；
  字型存入 Cache Storage，回訪即時載入。篆體因 CC BY-ND 不得改作，
  故不轉 woff2、不子集化，首次載入較重。另支援深色模式、黏性分節標題、
  `prefers-reduced-motion`／`forced-colors`；無 JS 時顯示全部字＋系統襯線兜底；
  `content-visibility` 跳過屏外渲染、支援行動版。

## 覆蓋率（漢字）

| 項目 | 篆 · 崇羲篆體 | 草 · 草書 | 合併（聯集） |
|------|------|------|------|
| 字型收錄漢字（含擴展/相容） | **11,603** | **17,183** | **19,234** |
| 其中可對應碼錶單字 | 11,603 | 17,175 | 19,226 |
| 字型有、碼錶無碼（補遺） | 0 | 8 | 8 |
| 碼錶單字總數 | 75,208 | 75,208 | 75,208 |
| 碼錶覆蓋率 | **15.43%** | **22.84%** | **25.56%** |

### 常用字表覆蓋率

| 常用字表 | 篆 · 崇羲篆體 | 草 · 草書 | 合併（聯集） |
|----------|------|------|------|
| 臺灣常用字（甲表 4808） | 4,808 / 4,808（100.00%） | 4,798 / 4,808（99.79%） | 4,808 / 4,808（100.00%） |
| 臺灣次常用字（乙表 6334） | 3,440 / 6,334（54.31%） | 6,114 / 6,334（96.53%） | 6,139 / 6,334（96.92%） |
| 香港常用字字形表（4762 條，含異體 4825 字） | 4,746 / 4,825（98.36%） | 4,802 / 4,825（99.52%） | 4,808 / 4,825（99.65%） |

未覆蓋字已輸出至 `missing_*.txt`（草書）、`missing_seal_*.txt`（篆體）、
`missing_union_*.txt`（聯集）；聯集字表與每字收錄旗標見 `union_chars.txt`。

## 線上預覽

開啟 `index.html` 即可，或透過 GitHub Pages 檢視：

```
https://yindbdhwethdb.github.io/tsao/
```

Cloudflare 鏡像（字體一年快取，重訪更快）：https://tsao-30c.pages.dev/

原草書單字型版：https://sujmao.github.io/tsao/

## 配套字典

同一字集、同一左篆右草成對展示的 MDict 字典（單字查閱）：
https://github.com/yindbdhwethdb/seal-tsao-dict （Release 下載 mdx/mdd）。

## 檔案

- `index.html` —— 頁面本體（內嵌樣式與載入腳本）
- `chongxi_seal.otf` —— 崇羲篆體原檔（未修改，CC BY-ND 3.0 TW 或其後版本）
- `caoshu.woff2` —— 由草书.ttf 轉出的網頁字型（上游）
- `草书.ttf` —— 草書原始字型
- `cangjie5.dict.yaml` —— 倉頡五代碼錶（排序依據）
- `union_chars.txt` —— 聯集字表（字、倉頡碼、篆/草收錄旗標）
- `covered_chars.txt` —— 草書已覆蓋字＋碼（上游）
- `variant-WordCharacter.json` / `hk_common_raw.txt` —— 臺港常用字表原始資料
- `coverage.py` / `build.py` / `analyze.py` —— 分析與產生腳本

## 字型來源

### 篆 · 崇羲篆體

- 中央研究院小學堂：https://xiaoxue.iis.sinica.edu.tw/chongxi/
- 作者：王心怡書寫，謝清俊、莊德明、季旭昇參與製作；中央研究院發布。
- 授權：CC 姓名標示-禁止改作 3.0 台灣及其後版本
  （CC BY-ND 3.0 TW or later）https://creativecommons.org/licenses/by-nd/3.0/tw/
- 本專案提供的 `chongxi_seal.otf` 與發布原件完全一致，未作任何修改。

### 草 · 草書（原版繁體中文，僅支援繁體，需切換輸入法）

**證明資訊來源（作者 mikhailcai、模仿孫過庭、免費放棄版權）**

- https://pptland.com/font/info/545
- https://www.maoken.com/freefonts/10811.html
- https://font.jz52.com/freefont/994.html
- https://www.maoken.com/all-fonts
- https://www.100font.com/thread-427.htm

**原版下載頁面（繁體版，非衍生版）**

- https://pptland.com/font/info/545
- https://www.maoken.com/freefonts/10811.html
- https://font.jz52.com/freefont/994.html
- https://font.nuanque.com/fanti/1630.html

這些連結均指向**原版繁體「草書」**（非简入繁出衍生版），檔案多為 4.5MB 左右的 .zip，
安裝後字體名稱顯示為「草書」。

## 更新紀錄

- **2026-12-18** —— 字形放大看細節：卡片內篆／草由 38px 增至 56px
  （小螢幕 30px 增至 44px），每行欄數相應減少（桌面 11→8 欄）。

- **2026-12-17** —— 建立本專案：fork 上游草書單字型版，加入崇羲篆體，
  左篆右草成對展示兩字型漢字聯集 19,234 字（皆收 9,552、
  僅篆 2,051、僅草 7,631），更新覆蓋統計；
  配套 MDict 字典另建 repo 發布。
- **2026-12-18** —— 頁首新增開關（Show all characters）：預設只顯示兩字型
  皆收的 9,552 字，開啟後顯示全部 19,234 字，分節計數同步
  更新，狀態可分享（`?all=1`）。字型載入現代化：不遮罩阻擋、`<head>` 內
  高優先級 fetch、進度條／進度膠囊（MB／百分比／預估秒數）、逐字型揭示、
  Cache Storage 回訪即時載入、深色模式、黏性分節標題、
  `prefers-reduced-motion`／`forced-colors` 支援。
- **2026-12-18** —— 依 Modern Web Guidance 審計再修：原生
  `<input type="checkbox" switch>` 開關、`font-size-adjust: from-font`、
  單字型字改 `hidden="until-found"`（開關關閉時 Ctrl+F 仍可找到，
  命中自動開啟開關）、首分節不用 `content-visibility`、切換分批
  `scheduler.yield()` 不阻塞輸入。
- **2026-12-18** —— 每字母區塊末行卡片不再拉寬填滿：卡片固定為行寬的
  固定比例（桌面 11 欄，窄螢幕依寬度減欄），末行與正常行同寬、靠左排列。

## 使用的 Google skill：Modern Web Guidance

本站 2026-12-18 的現代化升級使用 Chrome for Developers 的
**Modern Web Guidance** agent skill（Google／Chrome 官方）：

- 文件：https://developer.chrome.com/docs/modern-web-guidance
- 原始碼：https://github.com/GoogleChrome/modern-web-guidance
- 用法：`npx -y modern-web-guidance@latest search "<use case>"` 搜尋指南，
  `npx -y modern-web-guidance@latest retrieve "<guide-id>"` 取得指南全文；
  本站執行時以 `DISABLE_TELEMETRY=1` 關閉遙測，
  skill 版本 `2026_12_03-43a3eefc`。
- 本站檢索並落實的指南：`visually-stable-font-fallbacks`、
  `optimize-preload-priority`、`switch`、`defer-rendering-heavy-content`、
  `dark-mode`、`progress`、`spinner`、`search-hidden-content`、
  `performance`。
