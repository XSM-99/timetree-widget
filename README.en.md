<p align="center">
  <a href="README.md">🇹🇼 繁體中文</a> |
  <a href="README.en.md"><strong>🇺🇸 English</strong></a> |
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

# TimeTree Windows Desktop & Taskbar Widget

A lightweight Windows 10/11 TimeTree desktop widget powered by Microsoft Edge WebView2. It displays **today's schedule, time range, and event creator** directly on your taskbar, and lets you double-click to open TimeTree and add or edit events anytime.

> **Privacy**: Your TimeTree login session and personal calendar data are stored locally in `%LOCALAPPDATA%\TimeTreeWidget` and are never uploaded elsewhere.

---

## Key Features

- **Transparent Taskbar Agenda Bar**
  - Full taskbar height and transparent background showing `Creator-Event  Start-End` (or `All day`).
  - Automatically widens to fit the longest event of the day while keeping width steady during mouse-wheel scrolling.
  - **Mouse wheel** anywhere over the widget to cycle through events; **double-click** to open/hide TimeTree; **drag horizontally** along the taskbar with **magnetic snap & auto-follow** next to the `^` system tray chevron.
  - Auto-hides during fullscreen apps/videos; real-time background sync even when hidden, plus automatic midnight & cross-month updates.
- **Built-in In-Browser Settings Panel**
  - Docked neatly at the bottom of TimeTree's right toolbar (and accessible via taskbar/tray right-click), with instant live preview:
    - **Language**: Switch live between **繁體中文 / English / 日本語 / 한국어 / Español / Deutsch**.
    - **Display Date**: Switch between Today / Tomorrow / Custom Date (with date picker); browsing other months never wipes your widget.
    - **Display Content**: Creator name, start/end time, all-day events, second-line count, and side boundary bars.
    - **Appearance & Colors**: Accent bar color, event text color, subtitle color (native color picker + Auto), and font size (`8.5–16 pt`).
    - **Position & Size**: Show/hide taskbar bar, magnetic tray snap, auto-widen, base width, and quick alignment buttons.
    - **Window & System**: Web zoom (`80–150%`), always on top, start with Windows, and one-click reset.
- **Low-Memory & Self-Healing**
  - Starts hidden in the background; double-click or press `Alt + W` / `Ctrl + Alt + T` to open maximized.
  - Uses WebView2 `MemoryUsageTargetLevel.Low` + trimmed Chromium flags when minimized to tray, and auto-reloads on network reconnect.

---

## Installation

### Option 1: Portable Executable (Recommended, No Python Required)

1. Download **`TimeTreeWidget.exe`** from the **[Latest Release](https://github.com/XSM-99/timetree-widget/releases/latest)**.
2. Double-click `TimeTreeWidget.exe` to launch (if Windows SmartScreen prompts on first run, click *More info → Run anyway*).
3. Double-click the taskbar widget (or press `Alt + W`) to open the window and sign in to TimeTree once.

### Option 2: Run from Source

```powershell
git clone https://github.com/XSM-99/timetree-widget.git
cd timetree-widget
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\pythonw.exe app.py
```
