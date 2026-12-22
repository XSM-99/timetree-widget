<p align="center">
  <a href="README.md">🇹🇼 繁體中文</a> |
  <a href="README.en.md">🇺🇸 English</a> |
  <a href="README.ja.md"><strong>🇯🇵 日本語</strong></a> |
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

# TimeTree Windows デスクトップ＆タスクバーウィジェット

Microsoft Edge WebView2 を内蔵した軽量の Windows 10/11 向け TimeTree ウィジェットです。タスクバー上に**今日の予定・時間・作成者名**を直接表示し、ダブルクリックですぐに TimeTree を開いて予定を追加・編集できます。

> **プライバシー**：ログイン情報とカレンダーデータはローカルの `%LOCALAPPDATA%\TimeTreeWidget` にのみ保存されます。

---

## 主な機能

- **透明タスクバー予定バー**
  - タスクバーと同じ高さ・完全透過背景で `作成者-予定名  開始-終了時間`（終日は `終日`）を表示。
  - その日の最長の予定に合わせて幅を自動調整し、ホイール切替時に幅がガタつきません。
  - **マウスホイール**で予定を切替、**左ダブルクリック**でウィンドウ表示／非表示、**左右ドラッグ**で自由に配置（システムトレイ `^` の近くで**自動吸着＆自動追従**）。
  - フルスクリーン再生時は自動非表示。バックグラウンドでもリアルタイム同期し、日付変更（00:00）や月跨ぎも自動更新します。
- **ブラウザ内蔵「ウィジェット設定」パネル**
  - TimeTree 右側ツールバーの最下部に配置（タスクバー／トレイ右クリックからも起動可能）、変更は即時反映されます：
    - **言語切替**：**繁體中文 / English / 日本語 / 한국어 / Español / Deutsch** をリアルタイム切替。
    - **表示日付**：「今日 / 明日 / 日付指定」を切替可能。別月を閲覧してもタスクバーの予定は消えません。
    - **表示内容**：作成者名、開始・終了時間、終日予定、2行目の件数、左右の境界線。
    - **外観とカラー**：アクセント色、予定文字色、サブ文字色（カラーピッカー＋自動）、文字サイズ（`8.5–16 pt`）。
    - **位置とサイズ**：表示オンオフ、トレイ吸着、自動拡張、基本幅、ワンクリック整列。
    - **ウィンドウとシステム**：表示倍率（`80–150%`）、常に最前面、Windows 起動時に自動起動、初期設定リセット。
- **省メモリ設計**
  - 起動時はバックグラウンドで非表示待機。ダブルクリックまたは `Alt + W` / `Ctrl + Alt + T` で最大化表示。
  - 最小化時は WebView2 低メモリモード（`MemoryUsageTargetLevel.Low`）へ自動切替し、ネットワーク再接続時に自動リロードします。

---

## インストール方法

### 方法 1：ポータブル版をダウンロード（推奨・Python 不要）

1. **[Releases ページ](https://github.com/XSM-99/timetree-widget/releases/latest)** から **`TimeTreeWidget.exe`** をダウンロードします。
2. `TimeTreeWidget.exe` をダブルクリックして起動します（初回に SmartScreen 警告が出た場合は「詳細情報 → 実行」を選択）。
3. タスクバーのウィジェットをダブルクリック（または `Alt + W`）して TimeTree にログインすれば完了です。

### 方法 2：ソースコードから実行

```powershell
git clone https://github.com/XSM-99/timetree-widget.git
cd timetree-widget
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\pythonw.exe app.py
```
