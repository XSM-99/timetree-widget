<p align="center">
  <a href="README.md"><strong>🇹🇼 繁體中文</strong></a> |
  <a href="README.en.md">🇺🇸 English</a> |
  <a href="README.ja.md">🇯🇵 日本語</a> |
  <a href="README.ko.md">🇰🇷 한국어</a> |
  <a href="README.es.md">🇪🇸 Español</a> |
  <a href="README.de.md">🇩🇪 Deutsch</a>
</p>

<p align="center">
  <a href="https://github.com/XSM-99/timetree-widget/releases/latest">
    <img src="https://img.shields.io/github/v/release/XSM-99/timetree-widget?style=for-the-badge&color=2ECC87&label=RELEASE" alt="Release">
  </a>
  <a href="https://github.com/XSM-99/timetree-widget/releases/latest">
    <img src="https://img.shields.io/github/downloads/XSM-99/timetree-widget/total?style=for-the-badge&color=4CAF50&label=DOWNLOADS" alt="Downloads">
  </a>
  <a href="https://github.com/XSM-99/timetree-widget/stargazers">
    <img src="https://img.shields.io/github/stars/XSM-99/timetree-widget?style=for-the-badge&color=0078D4&label=STARS" alt="Stars">
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/PLATFORM-WINDOWS%2010%20%2F%2011-0078D4?style=for-the-badge&logo=windows11&logoColor=white" alt="Windows 10/11">
  <img src="https://img.shields.io/badge/PYTHON-3.10%2B-FFD43B?style=for-the-badge&logo=python&logoColor=306998" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/WEBVIEW2-EMBEDDED-2ECC87?style=for-the-badge" alt="WebView2">
</p>

# TimeTree Windows 桌面與工作列小工具

輕量級 Windows 11 TimeTree 桌面小工具，內嵌官方網頁版（WebView2），並在工作列上直接顯示**今天的行程、時間與建立者名字**，雙擊即可展開視窗新增／編輯行程。

> **隱私說明**：登入狀態與個人行程資料皆保存在本機 `%LOCALAPPDATA%\TimeTreeWidget`，不會寫入專案資料夾或上傳至外部伺服器。

---

## 主要功能

- **工作列今日行程條**
  - 全透明、與工作列等高，直接顯示行程（格式：`建立者-行程名稱  開始-結束時間`，全天行程顯示 `全天`）；寬度會依當日最長行程自動加寬，滾輪切換時維持固定寬度不跳動。
  - 滑鼠停在行程條範圍內，**滾輪上下捲動**即可切換當日的各個行程。
  - **左鍵雙擊**展開／隱藏 TimeTree 主視窗；**按住左右拖曳**可自由調整位置，拖近系統匣 `^` 按鈕時會**自動磁吸對齊並跟隨圖示增減移動**。
  - 全螢幕看影片或玩遊戲時自動隱藏；不論主視窗開啟或隱藏，行事曆增減皆會即時同步，跨日與跨月（如 `12/31 → 1/1`）亦自動更新。
- **瀏覽器內建「工具列設定選項」面板**
  - 直接整合於 TimeTree 右側工具列最下方（亦可由工作列／系統匣右鍵開啟），所有調整即時生效並存檔：
    - **多國語言**：支援 **繁體中文 / English / 日本語 / 한국어 / Español / Deutsch** 即時切換。
    - **顯示日期**：快速切換「今天 / 明天 / 指定日期」（內建日期選擇器），且翻閱其他月份時不會清空工作列行程。
    - **顯示內容**：建立者名字（`XX-行程`）、起訖時間、全天行程、第二行行程數、左右範圍邊線。
    - **外觀與顏色**：邊線強調色、主行程字色、副標題字色（內建調色盤與自動跟隨）、字體大小（`8.5–16 pt`）。
    - **位置與尺寸**：顯示／隱藏行程條、磁吸緊貼系統匣 `^`、依最長行程自動加寬、基礎寬度、移到左側／貼齊系統匣快速對齊。
    - **主視窗與系統**：網頁縮放（`80–150%`）、視窗置頂、開機自動啟動與一鍵恢復預設值。
- **標準可縮放主視窗與低記憶體模式**
  - 啟動後預設自動隱藏於背景（不跳出打擾），雙擊工作列行程條或按快捷鍵（`Alt + W` / `Ctrl + Alt + T`）即以**最大化**展開。
  - 按 `X` 縮小至系統匣時自動切換 WebView2 低記憶體模式（`MemoryUsageTargetLevel.Low`）；斷網重連或睡眠喚醒連回網路時自動重載恢復同步。

---

## 安裝與啟動方式

### 方式一：直接下載免安裝版（推薦，不需安裝 Python）

1. 前往本專案的 **[Releases 頁面](https://github.com/XSM-99/timetree-widget/releases/latest)** 下載 **`TimeTreeWidget.exe`**。
2. 直接雙擊 `TimeTreeWidget.exe` 即可啟動（首次執行若 Windows SmartScreen 跳出提示，點「其他資訊 → 仍要執行」即可）。
3. 啟動後主視窗會自動隱藏在背景，雙擊工作列行程條（或按 `Alt + W`）開啟視窗並登入 TimeTree 帳號，之後即會自動記住登入狀態。

### 方式二：從原始碼自行建置

```powershell
git clone https://github.com/XSM-99/timetree-widget.git
cd timetree-widget
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
```

編譯原生無黑窗啟動檔 `TimeTree小工具.exe`（可釘選到工作列）：

```powershell
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /nologo /target:winexe /optimize+ /win32icon:timetree_widget.ico /out:TimeTree小工具.exe launcher.cs
```

---

## 更新日誌（Changelog）

### 2026-12-22 (`v1.2.1`)
- **擴充 6 國語言**：新增 **한국어（韓文）/ Español（西班牙文）/ Deutsch（德文）** 介面即時切換與多語系 README（`README.ko.md`、`README.es.md`、`README.de.md`）。

### 2026-12-22 (`v1.2.0`)
- **內建多國語言切換**：於設定面板新增「語言 / Language」選項，支援 **繁體中文 / English / 日本語** 即時切換（涵蓋設定面板、右側按鈕、工作列行程條與系統匣選單）。
- **多語系 README 與動態徽章**：新增 `README.en.md`、`README.ja.md` 與 Shields.io 動態版本／下載／Stars 徽章。

### 2026-12-15
- **無行程顯示優化**：當日無行程時隱藏第二行提示文字，僅保留單行「今日無行程」並垂直置中，同時維持基礎寬度不跳動。

### 2026-12-14 (`v1.1.0` – `v1.1.1`)
- **內建「工具列設定選項」面板**：整合顯示日期（今天／明天／指定日期）、顯示內容、顏色、字體大小、位置／磁吸／寬度、縮放、置頂與開機自啟，並直接嵌於 TimeTree 右側工具列最下方。
- **跨月翻頁不跳掉 & 免安裝單檔發佈**：加入 React Query 快取備援，並透過 PyInstaller 發佈獨立免安裝 `TimeTreeWidget.exe`。

### 2026-12-10 – 2026-12-11
- 初版發佈、磁吸系統匣自動跟隨、自動加寬、高 DPI 修正、雙擊防誤觸、背景即時同步、跨日／跨月自動更新、斷網重連恢復與低記憶體優化。
