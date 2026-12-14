# TimeTree Windows 桌面與工作列小工具

輕量級 Windows 11 TimeTree 桌面小工具，內嵌官方網頁版（WebView2），並在工作列上直接顯示**今天的行程、時間與建立者名字**，點擊即可展開視窗新增／編輯行程。

> **隱私說明**：登入狀態與個人行程資料皆保存在本機 `%LOCALAPPDATA%\TimeTreeWidget`，不會寫入專案資料夾或上傳至外部伺服器。

---

## 主要功能

- **工作列今日行程條**
  - 全透明、與工作列等高，直接顯示今日行程，格式為：`建立者-行程名稱  開始-結束時間`（全天行程顯示 `全天`）；寬度會依當日最長行程自動加寬，滾輪切換時維持固定寬度不跳動。
  - 滑鼠停在行程條範圍內，**滾輪上下捲動**即可切換今天的各個行程。
  - **左鍵雙擊**展開／隱藏 TimeTree 主視窗；**按住左右拖曳**可自由調整位置，拖近系統匣 `^` 按鈕時會**自動磁吸對齊並跟隨圖示增減移動**。
  - 全螢幕看影片或玩遊戲時自動隱藏；右鍵可手動同步、移到左側／右側、隱藏或結束程式。
  - 不論主視窗開啟或隱藏，只要行事曆有新增／編輯／刪除即會即時同步；跨日與跨月（例如 `12/31 → 1/1`）也會自動切換更新。
- **標準可縮放主視窗**
  - 啟動後預設自動隱藏於背景（不跳出打擾），雙擊工作列行程條或按快捷鍵即以**最大化**展開。
  - 支援最小化、最大化、拖曳縮放與位置記憶，預設縮放 110% 方便閱讀。
  - 按 `X` 縮小至系統匣時會自動切換 WebView2 低記憶體模式（`MemoryUsageTargetLevel.Low`）並停用多餘 Chromium 背景功能，兼顧即時同步與記憶體效率。
  - 斷網重連或睡眠喚醒連回網路時自動重載頁面，確保背景即時同步不中斷。
- **快捷鍵與系統匣**
  - 全域快捷鍵：`Alt + W` 或 `Ctrl + Alt + T` 一鍵切換顯示／隱藏。
  - 系統匣右鍵選單支援：立即同步今日行程、畫面縮放（90%–130%）、視窗總是置頂、開機自動啟動。
- **原生啟動器（`launcher.cs`）**
  - 可編譯為無黑窗的 `TimeTree小工具.exe`，並直接釘選到 Windows 工作列；重複點擊時會透過 Named Event 毫秒級切換視窗。

---

## 系統需求

- Windows 10 / Windows 11（需已安裝 Microsoft Edge WebView2 Runtime，Windows 11 預設內建）
- Python 3.10+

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

使用 Windows 內建的 C# 編譯器編譯 `TimeTree小工具.exe`（可釘選到工作列）：

```powershell
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /nologo /target:winexe /optimize+ /win32icon:timetree_widget.ico /out:TimeTree小工具.exe launcher.cs
```

編譯完成後直接雙擊 `TimeTree小工具.exe` 即可啟動（若不編譯，也可以直接執行 `.\.venv\Scripts\pythonw.exe app.py`）。

---

## 檔案結構

| 檔案 | 說明 |
| :--- | :--- |
| `app.py` | 主程式（WebView2 視窗、工作列行程條、行程同步、系統匣與快捷鍵） |
| `launcher.cs` | 輕量 C# 啟動器原始碼（無黑窗啟動與單一實例切換） |
| `timetree_widget.ico` | 應用程式與系統匣圖示 |
| `requirements.txt` | Python 相依套件清單 |
| `.gitignore` | 排除 `.venv/`、`__pycache__/` 與編譯產物 |

---

## 更新日誌（Changelog）

### 2026-12-11
- **磁吸系統匣與自動跟隨**：拖曳工作列行程條靠近 `^` 隱藏圖示按鈕時自動磁吸對齊，並隨系統匣圖示增減自動左右跟隨不重疊。
- **依當日最長行程自動加寬**：小工具寬度依今天最長行程名稱自動調整（300px–680px），滾輪切換行程時寬度固定不跳動。
- **啟動與視窗體驗**：程式啟動後主視窗預設隱藏於背景，雙擊工作列行程條或按快捷鍵時預設以**最大化**開啟。
- **操作防誤觸**：工作列行程條改為**左鍵雙擊**才展開／隱藏視窗（單點不誤觸，滾輪切換行程與左右拖曳維持不變）。
- **高 DPI 與位置記憶修正**：修正 150% DPI 與重開機時 `taskbar_x` 被重置的問題，並將工作列兩行文字依工作列實際高度自動垂直置中。
- **即時同步與跨日／跨月自動更新**：訂閱 TimeTree 內部事件快取實現背景即時同步；跨過午夜 `00:00` 及跨月（如 `12/31 → 1/1`）自動切換新日期；斷網重連時自動重載恢復連線。
- **記憶體優化**：啟用 WebView2 低記憶體模式（`MemoryUsageTargetLevel.Low`）與精簡 Chromium 啟動參數，背景常駐記憶體大幅降低。

### 2026-12-10
- **初版發佈**：建立 Windows 11 TimeTree 桌面與工作列今日行程小工具（含建立者名稱、起訖時間、滾輪切換、系統匣、全域快捷鍵、開機自啟與原生 `launcher.cs` 啟動器）。

