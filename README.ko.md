<p align="center">
  <a href="README.md">🇹🇼 繁體中文</a> |
  <a href="README.en.md">🇺🇸 English</a> |
  <a href="README.ja.md">🇯🇵 日本語</a> |
  <a href="README.ko.md"><strong>🇰🇷 한국어</strong></a> |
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

# TimeTree Windows 데스크톱 및 작업 표시줄 위젯

Microsoft Edge WebView2 기반의 경량 Windows 10/11용 TimeTree 위젯입니다. 작업 표시줄에 **오늘의 일정, 시간, 작성자 이름**을 바로 표시하며, 더블클릭만으로 TimeTree 창을 열어 일정을 추가하거나 수정할 수 있습니다.

> **개인정보 보호**: 로그인 세션과 캘린더 데이터는 로컬 `%LOCALAPPDATA%\TimeTreeWidget`에만 저장되며 외부로 전송되지 않습니다.

---

## 주요 기능

- **투명 작업 표시줄 일정 바**
  - 작업 표시줄과 동일한 높이의 투명 배경에 `작성자-일정  시작-종료시간` (또는 `종일`) 형식으로 표시합니다.
  - 당일 가장 긴 일정에 맞춰 너비가 자동 확장되며, 마우스 휠로 전환할 때 너비가 흔들리지 않습니다.
  - **마우스 휠**로 일정 전환, **더블클릭**으로 창 열기/숨기기, **좌우 드래그**로 위치 이동 및 시스템 트레이 `^` 옆 **자석 고정 & 자동 추적**을 지원합니다.
  - 전체 화면 앱/동영상 실행 시 자동 숨김, 백그라운드 실시간 동기화, 자정(00:00) 및 월 변경 자동 업데이트를 지원합니다.
- **브라우저 내장「위젯 설정」패널**
  - TimeTree 오른쪽 툴바 하단에 통합되어 있으며(작업 표시줄/트레이 우클릭으로도 열기 가능), 변경 즉시 반영됩니다:
    - **다국어 지원**: **繁體中文 / English / 日本語 / 한국어 / Español / Deutsch** 실시간 전환.
    - **표시 날짜**: 오늘 / 내일 / 날짜 지정(날짜 선택기 포함) 전환 가능하며, 다른 달을 탐색해도 위젯 일정이 사라지지 않습니다.
    - **표시 내용**: 작성자 이름, 시작/종료 시간, 종일 일정, 둘째 줄 일정 개수, 좌우 경계선.
    - **외관 및 색상**: 강조 경계선 색상, 일정 글자 색상, 보조 글자 색상(색상 선택기 + 자동), 글꼴 크기(`8.5–16 pt`).
    - **위치 및 크기**: 표시 켜기/끄기, 트레이 자석 고정, 자동 확장, 기본 너비, 빠른 정렬 버튼.
    - **창 및 시스템**: 웹 확대/축소(`80–150%`), 항상 위에 표시, Windows 시작 시 자동 실행, 기본값 복원.
- **저메모리 및 자동 복구**
  - 실행 시 백그라운드에 숨겨져 시작하며, 더블클릭 또는 `Alt + W` / `Ctrl + Alt + T` 단축키로 최대화 상태로 엽니다.
  - 최소화 시 WebView2 저메모리 모드(`MemoryUsageTargetLevel.Low`)로 전환되며, 네트워크 재연결 시 자동으로 새로고침합니다.

---

## 설치 방법

### 방법 1: 무설치 실행 파일 다운로드 (권장, Python 불필요)

1. **[최신 릴리스](https://github.com/XSM-99/timetree-widget/releases/latest)** 에서 **`TimeTreeWidget.exe`** 를 다운로드합니다.
2. `TimeTreeWidget.exe`를 더블클릭하여 실행합니다(처음 실행 시 Windows SmartScreen 경고가 뜨면 *추가 정보 → 실행* 클릭).
3. 작업 표시줄 위젯을 더블클릭(또는 `Alt + W`)하여 TimeTree에 한 번 로그인하면 완료됩니다.

### 방법 2: 소스 코드에서 실행

```powershell
git clone https://github.com/XSM-99/timetree-widget.git
cd timetree-widget
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\pythonw.exe app.py
```
