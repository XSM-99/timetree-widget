import ctypes
import ctypes.wintypes as wintypes
import datetime
import json
import os
import sys
import threading
import time
import winreg
from pathlib import Path

# Trim unused Chromium features & renderer count in WebView2 before initialization
os.environ.setdefault(
    "WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS",
    "--renderer-process-limit=1 --process-per-site --disk-cache-size=16777216 "
    "--disable-extensions --disable-component-update --disable-background-networking "
    "--disable-features=Translate,BackForwardCache,MediaRouter,OptimizationHints",
)

import clr
clr.AddReference("System.Windows.Forms")
clr.AddReference("System.Drawing")
from System import Action
import System.Drawing as Drawing
import System.Windows.Forms as WinForms

from PIL import Image, ImageDraw
import pystray
import webview

APP_NAME = "TimeTreeWidget"
APP_TITLE = "TimeTree 小工具 (Alt+W)"
TIMETREE_URL = "https://timetreeapp.com/calendars"
RUN_REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"

APP_DATA_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / APP_NAME
WEBVIEW_DATA_DIR = APP_DATA_DIR / "WebView2Data"
CONFIG_PATH = APP_DATA_DIR / "config.json"
PROJECT_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
ICON_PATH = (APP_DATA_DIR / "timetree_widget.ico") if getattr(sys, "frozen", False) else (PROJECT_DIR / "timetree_widget.ico")

DEFAULT_CONFIG = {
    "x": None,
    "y": None,
    "width": 860,
    "height": 680,
    "on_top": False,
    "zoom": 1.10,
    "taskbar_widget": True,
    "taskbar_x": None,
    "taskbar_width": 300,
    "dock_to_tray": True,
    "auto_width": True,
    "show_creator": True,
    "show_time": True,
    "show_all_day": True,
    "show_count_line": True,
    "show_borders": True,
    "font_size": 11.0,
    "accent_color": "#2ECC87",
    "text_color": "",
    "subtext_color": "",
    "display_date_mode": "today",
    "custom_date": "",
    "language": "zh-TW",
}

I18N = {
    "zh-TW": {
        "fab_title": "工具列設定選項",
        "fab_html": "工具列<br>設定選項",
        "settings_title": "TimeTree 小工具設定",
        "close_tip": "關閉 (Esc)",
        "sec_lang": "語言 / Language",
        "sec_date": "顯示日期",
        "mode_today": "今天",
        "mode_tomorrow": "明天",
        "mode_custom": "指定日期",
        "sec_display": "顯示內容",
        "chk_creator": "建立者名字 (XX-行程)",
        "chk_time": "起訖時間",
        "chk_allday": "全天行程",
        "chk_line2": "第二行行程數",
        "chk_borders": "左右範圍邊線",
        "sec_style": "外觀與顏色",
        "lbl_accent": "邊線強調色",
        "lbl_text": "主行程字色",
        "lbl_subtext": "副標題字色",
        "btn_auto": "自動",
        "lbl_fontsize": "字體大小 (pt)",
        "sec_pos": "位置與尺寸",
        "chk_tb": "顯示工作列行程條",
        "chk_dock": "磁吸緊貼系統匣 ^",
        "chk_autow": "依最長行程自動加寬",
        "lbl_basew": "基礎寬度 (px)",
        "btn_left": "移到左側",
        "btn_tray": "貼齊系統匣",
        "sec_sys": "主視窗與系統",
        "lbl_zoom": "網頁縮放 (%)",
        "chk_ontop": "視窗總是置頂",
        "chk_autostart": "開機自動啟動",
        "btn_reset": "恢復預設值",
        "btn_done": "完成",
        "all_day": "全天",
        "prefix_today": "今日",
        "prefix_tomorrow": "明日({m}/{d})",
        "login_l1": "TimeTree 請點此登入",
        "login_l2": "登入後顯示行程",
        "loading_l1": "TimeTree 同步{prefix}行程...",
        "loading_l2": "雙擊展開視窗",
        "need_month_l1": "{y}/{m} 尚未載入",
        "need_month_l2": "請在 TimeTree 翻到 {y}/{m}",
        "empty_l1": "{prefix}無行程",
        "count_one": "{prefix} 1 個行程",
        "count_many": "{prefix} {total} 個行程 ({idx}/{total}) ⇅",
        "m_toggle": "顯示 / 隱藏視窗 (Alt+W)",
        "m_settings": "設定...",
        "m_sync": "立即更新行程",
        "m_home": "回到行事曆首頁",
        "m_reload": "重新整理",
        "m_show_tb": "顯示工作列行程小工具",
        "m_dock": "緊貼系統匣左側（自動跟隨）",
        "m_left": "移到工作列左側",
        "m_right": "移到工作列右側",
        "m_hide_tb": "隱藏工作列行程條",
        "m_ontop": "視窗總是置頂",
        "m_zoom": "畫面縮放",
        "m_autostart": "開機自動啟動",
        "m_quit": "結束小工具",
    },
    "en": {
        "fab_title": "Widget Settings",
        "fab_html": "Widget<br>Settings",
        "settings_title": "TimeTree Widget Settings",
        "close_tip": "Close (Esc)",
        "sec_lang": "Language",
        "sec_date": "Display Date",
        "mode_today": "Today",
        "mode_tomorrow": "Tomorrow",
        "mode_custom": "Custom",
        "sec_display": "Display Content",
        "chk_creator": "Creator Name (Name-Event)",
        "chk_time": "Start & End Time",
        "chk_allday": "All-Day Events",
        "chk_line2": "Second Line (Count)",
        "chk_borders": "Side Boundary Bars",
        "sec_style": "Appearance & Colors",
        "lbl_accent": "Accent Bar Color",
        "lbl_text": "Event Text Color",
        "lbl_subtext": "Subtitle Color",
        "btn_auto": "Auto",
        "lbl_fontsize": "Font Size (pt)",
        "sec_pos": "Position & Size",
        "chk_tb": "Show Taskbar Widget",
        "chk_dock": "Snap to System Tray ^",
        "chk_autow": "Auto-Widen for Long Events",
        "lbl_basew": "Base Width (px)",
        "btn_left": "Move Left",
        "btn_tray": "Snap to Tray",
        "sec_sys": "Window & System",
        "lbl_zoom": "Web Zoom (%)",
        "chk_ontop": "Always on Top",
        "chk_autostart": "Start with Windows",
        "btn_reset": "Reset Defaults",
        "btn_done": "Done",
        "all_day": "All day",
        "prefix_today": "Today",
        "prefix_tomorrow": "Tmrw({m}/{d})",
        "login_l1": "Sign in to TimeTree",
        "login_l2": "Double-click to sign in",
        "loading_l1": "Syncing {prefix}...",
        "loading_l2": "Double-click to open",
        "need_month_l1": "{y}/{m} not loaded",
        "need_month_l2": "Open {y}/{m} in TimeTree",
        "empty_l1": "{prefix}: No events",
        "count_one": "{prefix} • 1 event",
        "count_many": "{prefix} • {total} events ({idx}/{total}) ⇅",
        "m_toggle": "Show / Hide Window (Alt+W)",
        "m_settings": "Settings...",
        "m_sync": "Sync Events Now",
        "m_home": "Calendar Home",
        "m_reload": "Reload Page",
        "m_show_tb": "Show Taskbar Widget",
        "m_dock": "Snap to Tray (Auto-Follow)",
        "m_left": "Move to Left",
        "m_right": "Move to Right",
        "m_hide_tb": "Hide Taskbar Widget",
        "m_ontop": "Always on Top",
        "m_zoom": "Zoom",
        "m_autostart": "Start with Windows",
        "m_quit": "Quit",
    },
    "ja": {
        "fab_title": "ウィジェット設定",
        "fab_html": "ウィジェット<br>設定",
        "settings_title": "TimeTree ウィジェット設定",
        "close_tip": "閉じる (Esc)",
        "sec_lang": "言語 / Language",
        "sec_date": "表示する日付",
        "mode_today": "今日",
        "mode_tomorrow": "明日",
        "mode_custom": "日付指定",
        "sec_display": "表示内容",
        "chk_creator": "作成者名 (名前-予定)",
        "chk_time": "開始・終了時間",
        "chk_allday": "終日の予定",
        "chk_line2": "2行目の件数表示",
        "chk_borders": "左右の境界線",
        "sec_style": "外観とカラー",
        "lbl_accent": "アクセント色",
        "lbl_text": "予定の文字色",
        "lbl_subtext": "サブテキスト色",
        "btn_auto": "自動",
        "lbl_fontsize": "文字サイズ (pt)",
        "sec_pos": "位置とサイズ",
        "chk_tb": "タスクバー予定を表示",
        "chk_dock": "トレイ左に吸着 ^",
        "chk_autow": "長い予定に合わせて自動拡張",
        "lbl_basew": "基本幅 (px)",
        "btn_left": "左へ移動",
        "btn_tray": "トレイに吸着",
        "sec_sys": "ウィンドウとシステム",
        "lbl_zoom": "表示倍率 (%)",
        "chk_ontop": "常に最前面に表示",
        "chk_autostart": "Windows起動時に自動起動",
        "btn_reset": "初期設定に戻す",
        "btn_done": "完了",
        "all_day": "終日",
        "prefix_today": "今日",
        "prefix_tomorrow": "明日({m}/{d})",
        "login_l1": "TimeTree にログイン",
        "login_l2": "ダブルクリックで開く",
        "loading_l1": "{prefix}の予定を同期中...",
        "loading_l2": "ダブルクリックで開く",
        "need_month_l1": "{y}/{m} 未読み込み",
        "need_month_l2": "TimeTreeで {y}/{m} を表示",
        "empty_l1": "{prefix}の予定なし",
        "count_one": "{prefix} 1 件の予定",
        "count_many": "{prefix} {total} 件の予定 ({idx}/{total}) ⇅",
        "m_toggle": "ウィンドウ表示 / 非表示 (Alt+W)",
        "m_settings": "設定...",
        "m_sync": "今すぐ予定を同期",
        "m_home": "カレンダーホーム",
        "m_reload": "再読み込み",
        "m_show_tb": "タスクバー予定を表示",
        "m_dock": "トレイ左に吸着（自動追従）",
        "m_left": "タスクバー左側へ",
        "m_right": "タスクバー右側へ",
        "m_hide_tb": "タスクバー予定を隠す",
        "m_ontop": "常に最前面に表示",
        "m_zoom": "表示倍率",
        "m_autostart": "Windows起動時に自動起動",
        "m_quit": "終了",
    },
    "ko": {
        "fab_title": "위젯 설정",
        "fab_html": "위젯<br>설정",
        "settings_title": "TimeTree 위젯 설정",
        "close_tip": "닫기 (Esc)",
        "sec_lang": "언어 / Language",
        "sec_date": "표시 날짜",
        "mode_today": "오늘",
        "mode_tomorrow": "내일",
        "mode_custom": "날짜 지정",
        "sec_display": "표시 내용",
        "chk_creator": "작성자 이름 (이름-일정)",
        "chk_time": "시작/종료 시간",
        "chk_allday": "종일 일정",
        "chk_line2": "둘째 줄 일정 개수",
        "chk_borders": "좌우 경계선",
        "sec_style": "외관 및 색상",
        "lbl_accent": "강조 경계선 색상",
        "lbl_text": "일정 글자 색상",
        "lbl_subtext": "보조 글자 색상",
        "btn_auto": "자동",
        "lbl_fontsize": "글꼴 크기 (pt)",
        "sec_pos": "위치 및 크기",
        "chk_tb": "작업 표시줄 위젯 표시",
        "chk_dock": "시스템 트레이에 자석 고정 ^",
        "chk_autow": "긴 일정에 맞춰 자동 확장",
        "lbl_basew": "기본 너비 (px)",
        "btn_left": "왼쪽으로 이동",
        "btn_tray": "트레이에 붙이기",
        "sec_sys": "창 및 시스템",
        "lbl_zoom": "웹 확대/축소 (%)",
        "chk_ontop": "창 항상 위에 표시",
        "chk_autostart": "Windows 시작 시 자동 실행",
        "btn_reset": "기본값 복원",
        "btn_done": "완료",
        "all_day": "종일",
        "prefix_today": "오늘",
        "prefix_tomorrow": "내일({m}/{d})",
        "login_l1": "TimeTree 로그인",
        "login_l2": "더블클릭하여 로그인",
        "loading_l1": "{prefix} 일정 동기화 중...",
        "loading_l2": "더블클릭하여 열기",
        "need_month_l1": "{y}/{m} 불러오지 않음",
        "need_month_l2": "TimeTree에서 {y}/{m} 열기",
        "empty_l1": "{prefix} 일정 없음",
        "count_one": "{prefix} 일정 1개",
        "count_many": "{prefix} 일정 {total}개 ({idx}/{total}) ⇅",
        "m_toggle": "창 표시 / 숨기기 (Alt+W)",
        "m_settings": "설정...",
        "m_sync": "지금 일정 동기화",
        "m_home": "캘린더 홈",
        "m_reload": "새로 고침",
        "m_show_tb": "작업 표시줄 위젯 표시",
        "m_dock": "트레이 왼쪽에 고정 (자동 추적)",
        "m_left": "작업 표시줄 왼쪽으로",
        "m_right": "작업 표시줄 오른쪽으로",
        "m_hide_tb": "작업 표시줄 위젯 숨기기",
        "m_ontop": "창 항상 위에 표시",
        "m_zoom": "화면 배율",
        "m_autostart": "Windows 시작 시 자동 실행",
        "m_quit": "종료",
    },
    "es": {
        "fab_title": "Ajustes del widget",
        "fab_html": "Ajustes<br>Widget",
        "settings_title": "Ajustes de TimeTree Widget",
        "close_tip": "Cerrar (Esc)",
        "sec_lang": "Idioma / Language",
        "sec_date": "Fecha mostrada",
        "mode_today": "Hoy",
        "mode_tomorrow": "Mañana",
        "mode_custom": "Elegir fecha",
        "sec_display": "Contenido visible",
        "chk_creator": "Nombre del autor (Autor-Evento)",
        "chk_time": "Hora de inicio y fin",
        "chk_allday": "Eventos de todo el día",
        "chk_line2": "Segunda línea (contador)",
        "chk_borders": "Bordes laterales",
        "sec_style": "Apariencia y colores",
        "lbl_accent": "Color de acento",
        "lbl_text": "Color del evento",
        "lbl_subtext": "Color del subtítulo",
        "btn_auto": "Auto",
        "lbl_fontsize": "Tamaño de fuente (pt)",
        "sec_pos": "Posición y tamaño",
        "chk_tb": "Mostrar barra en tareas",
        "chk_dock": "Acoplar a la bandeja ^",
        "chk_autow": "Autoajustar ancho",
        "lbl_basew": "Ancho base (px)",
        "btn_left": "Mover a izq.",
        "btn_tray": "Acoplar a bandeja",
        "sec_sys": "Ventana y sistema",
        "lbl_zoom": "Zoom web (%)",
        "chk_ontop": "Siempre visible",
        "chk_autostart": "Iniciar con Windows",
        "btn_reset": "Restablecer",
        "btn_done": "Listo",
        "all_day": "Todo el día",
        "prefix_today": "Hoy",
        "prefix_tomorrow": "Mañ.({m}/{d})",
        "login_l1": "Inicia sesión en TimeTree",
        "login_l2": "Doble clic para entrar",
        "loading_l1": "Sincronizando {prefix}...",
        "loading_l2": "Doble clic para abrir",
        "need_month_l1": "{y}/{m} sin cargar",
        "need_month_l2": "Abre {y}/{m} en TimeTree",
        "empty_l1": "{prefix}: Sin eventos",
        "count_one": "{prefix} • 1 evento",
        "count_many": "{prefix} • {total} eventos ({idx}/{total}) ⇅",
        "m_toggle": "Mostrar / Ocultar ventana (Alt+W)",
        "m_settings": "Ajustes...",
        "m_sync": "Sincronizar ahora",
        "m_home": "Inicio del calendario",
        "m_reload": "Recargar página",
        "m_show_tb": "Mostrar widget en barra",
        "m_dock": "Acoplar a bandeja (automático)",
        "m_left": "Mover a la izquierda",
        "m_right": "Mover a la derecha",
        "m_hide_tb": "Ocultar widget de barra",
        "m_ontop": "Siempre visible",
        "m_zoom": "Zoom",
        "m_autostart": "Iniciar con Windows",
        "m_quit": "Salir",
    },
    "de": {
        "fab_title": "Widget-Einstellungen",
        "fab_html": "Widget-<br>Optionen",
        "settings_title": "TimeTree Widget-Einstellungen",
        "close_tip": "Schließen (Esc)",
        "sec_lang": "Sprache / Language",
        "sec_date": "Anzeigedatum",
        "mode_today": "Heute",
        "mode_tomorrow": "Morgen",
        "mode_custom": "Datum wählen",
        "sec_display": "Anzeigeinhalt",
        "chk_creator": "Erstellername (Name-Termin)",
        "chk_time": "Start- & Endzeit",
        "chk_allday": "Ganztägige Termine",
        "chk_line2": "Zweite Zeile (Anzahl)",
        "chk_borders": "Seitliche Begrenzungen",
        "sec_style": "Darstellung & Farben",
        "lbl_accent": "Akzentfarbe",
        "lbl_text": "Termin-Textfarbe",
        "lbl_subtext": "Untertitel-Farbe",
        "btn_auto": "Auto",
        "lbl_fontsize": "Schriftgröße (pt)",
        "sec_pos": "Position & Größe",
        "chk_tb": "Taskleisten-Widget anzeigen",
        "chk_dock": "Am Systemtray andocken ^",
        "chk_autow": "Breite automatisch anpassen",
        "lbl_basew": "Basisbreite (px)",
        "btn_left": "Nach links",
        "btn_tray": "Am Tray andocken",
        "sec_sys": "Fenster & System",
        "lbl_zoom": "Web-Zoom (%)",
        "chk_ontop": "Immer im Vordergrund",
        "chk_autostart": "Mit Windows starten",
        "btn_reset": "Zurücksetzen",
        "btn_done": "Fertig",
        "all_day": "Ganztägig",
        "prefix_today": "Heute",
        "prefix_tomorrow": "Morg.({m}/{d})",
        "login_l1": "Bei TimeTree anmelden",
        "login_l2": "Doppelklick zum Anmelden",
        "loading_l1": "Synchronisiere {prefix}...",
        "loading_l2": "Doppelklick zum Öffnen",
        "need_month_l1": "{y}/{m} nicht geladen",
        "need_month_l2": "{y}/{m} in TimeTree öffnen",
        "empty_l1": "{prefix}: Keine Termine",
        "count_one": "{prefix} • 1 Termin",
        "count_many": "{prefix} • {total} Termine ({idx}/{total}) ⇅",
        "m_toggle": "Fenster zeigen / ausblenden (Alt+W)",
        "m_settings": "Einstellungen...",
        "m_sync": "Termine jetzt synchronisieren",
        "m_home": "Kalender-Startseite",
        "m_reload": "Seite neu laden",
        "m_show_tb": "Taskleisten-Widget anzeigen",
        "m_dock": "Am Tray andocken (Auto-Folgen)",
        "m_left": "Nach links verschieben",
        "m_right": "Nach rechts verschieben",
        "m_hide_tb": "Taskleisten-Widget ausblenden",
        "m_ontop": "Immer im Vordergrund",
        "m_zoom": "Zoom",
        "m_autostart": "Mit Windows starten",
        "m_quit": "Beenden",
    },
}

# Win32 constants
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_NOREPEAT = 0x4000
WM_HOTKEY = 0x0312
WM_QUIT = 0x0012
SPI_GETWORKAREA = 0x0030
GWLP_HWNDPARENT = -8
GWL_EXSTYLE = -20
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000
HWND_TOPMOST = -1
SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOACTIVATE = 0x0010

HOTKEY_ALT_W = 1
HOTKEY_CTRL_ALT_T = 2
TOGGLE_EVENT_NAME = "Local\\TimeTreeWidgetToggleEvent_v1"
EVENT_MODIFY_STATE = 0x0002
INFINITE = 0xFFFFFFFF
WAIT_OBJECT_0 = 0x00000000

# Private WinDLL instances so argtypes never collide with pywebview's windll singletons
user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
psapi = ctypes.WinDLL("psapi", use_last_error=True)

user32.GetForegroundWindow.argtypes = []
user32.GetForegroundWindow.restype = wintypes.HWND
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetWindowThreadProcessId.restype = wintypes.DWORD
user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
user32.GetWindowLongW.restype = ctypes.c_long
user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
user32.SetWindowLongW.restype = ctypes.c_long
user32.SetWindowPos.argtypes = [
    wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
    ctypes.c_int, ctypes.c_int, wintypes.UINT,
]
user32.SetWindowPos.restype = wintypes.BOOL
user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
user32.FindWindowW.restype = wintypes.HWND
user32.FindWindowExW.argtypes = [wintypes.HWND, wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR]
user32.FindWindowExW.restype = wintypes.HWND
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetWindowRect.restype = wintypes.BOOL
user32.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.HWND]
user32.SetWindowLongPtrW.restype = wintypes.HWND
kernel32.CreateEventW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR]
kernel32.CreateEventW.restype = wintypes.HANDLE
kernel32.OpenEventW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
kernel32.OpenEventW.restype = wintypes.HANDLE
kernel32.SetEvent.argtypes = [wintypes.HANDLE]
kernel32.SetEvent.restype = wintypes.BOOL
kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
kernel32.WaitForSingleObject.restype = wintypes.DWORD
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.CloseHandle.restype = wintypes.BOOL


EXTRACT_TODAY_EVENTS_JS = r"""
(function() {
  try {
    const path = (window.location.pathname || '').toLowerCase();
    const host = (window.location.hostname || '').toLowerCase();
    if (!host.includes('timetree') || path.includes('signin') || path.includes('login') || path.includes('signup')) {
      return JSON.stringify({ status: 'login', events: [] });
    }

    const targetIso = "__TARGET_ISO__";
    const now = new Date();
    const fallbackIso = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`;
    const iso = /^\d{4}-\d{2}-\d{2}$/.test(targetIso) ? targetIso : fallbackIso;
    const [tY, tM, tD] = iso.split('-').map(Number);

    const cell = document.querySelector(`[data-drop-cell-date="${iso}"]`)
      || document.querySelector(`[data-date="${iso}"]`);

    // Always locate React Query cache from any calendar node so we can read today's events even when viewing another month
    const anchor = cell || document.querySelector('[data-drop-cell-date], [data-date]') || document.querySelector('#root') || document.body;
    let qc = null;
    try {
      const fkRoot = anchor && Object.keys(anchor).find(k => k.startsWith('__reactFiber'));
      let rf = fkRoot ? anchor[fkRoot] : null;
      for (let d = 0; d < 80 && rf; d++, rf = rf.return) {
        const rp = rf.memoizedProps;
        if (rp && rp.client && typeof rp.client.getQueryCache === 'function') {
          qc = rp.client.getQueryCache();
          break;
        }
      }
    } catch (_) {}

    function dtToDateStr(dt, isAllDay) {
      if (!dt) return '';
      if (dt.isLuxonDateTime) {
        if (isAllDay) {
          const s = dt.toISO ? dt.toISO() : '';
          if (s && s.length >= 10) return s.slice(0, 10);
        }
        return `${dt.year}-${String(dt.month).padStart(2, '0')}-${String(dt.day).padStart(2, '0')}`;
      }
      if (typeof dt === 'number') {
        const d = new Date(dt);
        if (!isNaN(d.getTime())) {
          if (isAllDay) return d.toISOString().slice(0, 10);
          return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
        }
      }
      const s = String(dt);
      return s.length >= 10 ? s.slice(0, 10) : '';
    }

    function dtToHHMM(dt) {
      if (!dt) return '';
      if (dt.isLuxonDateTime && typeof dt.hour === 'number' && typeof dt.minute === 'number') {
        return String(dt.hour).padStart(2, '0') + ':' + String(dt.minute).padStart(2, '0');
      }
      const d = new Date(dt);
      if (!isNaN(d.getTime())) {
        return String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
      }
      return '';
    }

    // Build creator-name lookup from React Query cache (calendar_users + sqlite events)
    const userByCalAndId = {};
    const userById = {};
    const authorByEventId = {};
    let cachedTodayMonthEvents = null;
    const todayMs = new Date(tY, tM - 1, tD, 12, 0, 0).getTime();
    try {
      if (qc) {
        for (const q of qc.getAll()) {
          const k = q.queryKey;
          const d = q.state && q.state.data;
          if (!Array.isArray(k) || !d) continue;
          if (k[0] === 'v2' && k[1] === 'calendars' && k[3] === 'users' && Array.isArray(d.calendar_users)) {
            const calId = k[2];
            for (const u of d.calendar_users) {
              if (!u || !u.name) continue;
              const nm = String(u.name).trim();
              if (u.user_id != null) {
                userByCalAndId[`${calId}:${u.user_id}`] = nm;
                if (!userById[String(u.user_id)]) userById[String(u.user_id)] = nm;
              }
              if (u.id != null) {
                userByCalAndId[`${calId}:${u.id}`] = nm;
                if (!userById[String(u.id)]) userById[String(u.id)] = nm;
              }
            }
          }
          if (k[0] === 'v1' && k[1] === 'user' && d.user && d.user.id != null && d.user.name) {
            if (!userById[String(d.user.id)]) userById[String(d.user.id)] = String(d.user.name).trim();
          }
        }
        for (const q of qc.getAll()) {
          const k = q.queryKey;
          const d = q.state && q.state.data;
          if (Array.isArray(k) && k[0] === 'sqlite' && k[1] === 'events' && k[2] === 'duration' && Array.isArray(d)) {
            const params = k[3];
            if (params && typeof params.startAt === 'number' && typeof params.endAt === 'number'
                && todayMs >= params.startAt && todayMs <= params.endAt) {
              cachedTodayMonthEvents = d;
            }
            for (const se of d) {
              if (!se || se.authorId == null) continue;
              const calKey = `${se.calendarId}:${se.authorId}`;
              const authorName = userByCalAndId[calKey] || userById[String(se.authorId)] || '';
              if (!authorName) continue;
              if (se.id != null) authorByEventId[String(se.id)] = authorName;
              if (se.primaryId != null) authorByEventId[String(se.primaryId)] = authorName;
              if (se.uuid) authorByEventId[String(se.uuid)] = authorName;
            }
          }
        }
      }
    } catch (_) {}

    // Primary: read expanded events from current month's calendar grid if today's cell is visible
    let rawEvents = null;
    if (cell) {
      const scope = cell.closest('main') || document;
      const allBtns = Array.from(scope.querySelectorAll('button'));
      const priorityNodes = [];
      for (let i = allBtns.length - 1; i >= 0; i--) {
        const t = (allBtns[i].textContent || '').trim();
        if (t && !/^\d{1,2}$/.test(t)) priorityNodes.push(allBtns[i]);
      }
      priorityNodes.push(cell);
      for (let i = 0; i < priorityNodes.length && !rawEvents; i++) {
        const node = priorityNodes[i];
        const fk = Object.keys(node).find(k => k.startsWith('__reactFiber'));
        let f = fk ? node[fk] : null;
        for (let d = 0; d < 24 && f; d++, f = f.return) {
          const p = f.memoizedProps;
          if (!p || typeof p !== 'object') continue;
          if (Array.isArray(p.events)) {
            if (p.events.length === 0 && 'startWeekday' in p) {
              rawEvents = p.events;
              break;
            }
            if (p.events.length > 0) {
              const first = p.events[0];
              if (first && typeof first === 'object' && 'title' in first && 'startAt' in first && 'endAt' in first && !('workday' in first)) {
                rawEvents = p.events;
                break;
              }
            }
          }
        }
      }
    }

    // Fallback when browsing another month: read today's cached month directly from React Query sqlite cache
    if (!rawEvents && cachedTodayMonthEvents) {
      rawEvents = cachedTodayMonthEvents;
    }

    if (!rawEvents) {
      const hasAnyCell = Boolean(document.querySelector('[data-drop-cell-date], [data-date]'));
      return JSON.stringify({ status: hasAnyCell ? 'need_month' : 'loading', date: iso, events: [] });
    }

    const todayItems = [];
    const seen = new Set();
    for (const ev of rawEvents) {
      if (!ev || !ev.title) continue;
      const isTimed = Boolean(ev.timedEventTitleColor || ev.timedEventCellColor)
        || (ev.allDay === false || ev.all_day === false);
      const isAllDay = !isTimed;

      const sDate = dtToDateStr(ev.startAt, isAllDay);
      const eDate = dtToDateStr(ev.endAt, isAllDay) || sDate;
      if (!sDate) continue;
      if (iso < sDate || iso > eDate) continue;

      const title = String(ev.title).replace(/\s+/g, ' ').trim();
      if (!title) continue;

      let timeLabel = '全天';
      let sortKey = '00:00';
      if (isTimed) {
        const sh = dtToHHMM(ev.startAt);
        const eh = dtToHHMM(ev.endAt);
        if (sh && eh && eh !== sh) {
          timeLabel = `${sh}-${eh}`;
        } else if (sh) {
          timeLabel = sh;
        }
        sortKey = sh || '23:59';
      }

      const rawId = ev.id != null ? String(ev.id) : '';
      const baseId = rawId.includes('_') ? rawId.split('_')[0] : rawId;
      const creator = authorByEventId[rawId] || authorByEventId[baseId] || '';
      const uniq = rawId + '|' + creator + '|' + title + '|' + timeLabel;
      if (!seen.has(uniq)) {
        seen.add(uniq);
        todayItems.push({ isAllDay, sortKey, creator, title, time: timeLabel });
      }
    }

    todayItems.sort((a, b) => {
      if (a.isAllDay !== b.isAllDay) return a.isAllDay ? -1 : 1;
      return a.sortKey.localeCompare(b.sortKey);
    });

    return JSON.stringify({
      status: 'ok',
      date: iso,
      events: todayItems.slice(0, 15).map(x => ({
        creator: x.creator,
        title: x.title,
        time: x.time,
        isAllDay: x.isAllDay,
      })),
    });
  } catch (e) {
    return JSON.stringify({ status: 'error', events: [] });
  }
})();
"""

WATCH_EVENTS_JS = r"""
(function() {
  if (window.__ttEventWatcherInstalled) return true;
  const anchor = document.querySelector('[data-drop-cell-date]') || document.querySelector('#root') || document.body;
  if (!anchor) return false;
  const fk = Object.keys(anchor).find(k => k.startsWith('__reactFiber'));
  let f = fk ? anchor[fk] : null;
  let qc = null;
  for (let d = 0; d < 80 && f; d++, f = f.return) {
    const p = f.memoizedProps;
    if (p && p.client && typeof p.client.getQueryCache === 'function') {
      qc = p.client.getQueryCache();
      break;
    }
  }
  if (!qc || typeof qc.subscribe !== 'function') return false;
  window.__ttEventWatcherInstalled = true;
  // Auto-reload when network reconnects (e.g. Wi-Fi switch or wake from sleep) so live sync self-heals
  window.addEventListener('online', () => {
    setTimeout(() => { window.location.reload(); }, 2000);
  });
  let timer = null;
  qc.subscribe((evt) => {
    const k = evt && evt.query && evt.query.queryKey;
    if (Array.isArray(k) && k[0] === 'sqlite' && k[1] === 'events') {
      if (timer) clearTimeout(timer);
      timer = setTimeout(() => {
        timer = null;
        if (window.pywebview && window.pywebview.api && window.pywebview.api.on_events_changed) {
          window.pywebview.api.on_events_changed();
        }
      }, 400);
    }
  });
  return true;
})();
"""

SETTINGS_FAB_JS = r"""
(function() {
  const fabTitle = __FAB_TITLE__;
  const fabHtml = __FAB_HTML__;
  let btn = document.getElementById('tt-settings-fab');
  if (btn) {
    btn.title = fabTitle;
    btn.setAttribute('aria-label', fabTitle);
    btn.innerHTML = '<span style="font-size:18px;line-height:1;">⚙</span><span style="font-size:9.5px;line-height:1.15;margin-top:2px;text-align:center;">' + fabHtml + '</span>';
    return true;
  }
  const refBtn = document.querySelector('button[aria-label="行事曆設定"]')
    || document.querySelector('button[aria-label="Calendar Settings"]')
    || document.querySelector('button[aria-label="カレンダー設定"]')
    || document.querySelector('button[aria-label="캘린더 설정"]')
    || document.querySelector('button[aria-label="Ajustes del calendario"]')
    || document.querySelector('button[aria-label="Kalendereinstellungen"]')
    || document.querySelector('[data-test-id="sidebar-notice-button"]')
    || document.querySelector('[data-test-id="sidebar-activity-button"]');

  btn = document.createElement('button');
  btn.id = 'tt-settings-fab';
  btn.type = 'button';
  btn.title = fabTitle;
  btn.setAttribute('aria-label', fabTitle);

  if (refBtn && refBtn.parentElement) {
    let bar = refBtn.parentElement;
    if (bar.children.length === 1 && bar.parentElement && bar.parentElement.children.length > 1) {
      bar = bar.parentElement;
    }
    btn.innerHTML = '<span style="font-size:18px;line-height:1;">⚙</span><span style="font-size:9.5px;line-height:1.15;margin-top:2px;text-align:center;">' + fabHtml + '</span>';
    btn.style.cssText = [
      'width:60px', 'height:60px', 'display:flex', 'flex-direction:column',
      'align-items:center', 'justify-content:center', 'padding:0', 'margin:0',
      'background:transparent', 'border:none', 'color:#2ECC87', 'cursor:pointer',
      'font-family:"Microsoft JhengHei UI","Segoe UI",sans-serif', 'font-weight:600',
      'box-sizing:border-box', 'flex-shrink:0', 'transition:background 0.12s',
    ].join(';');
    btn.onmouseenter = () => { btn.style.background = 'rgba(46,204,135,0.14)'; };
    btn.onmouseleave = () => { btn.style.background = 'transparent'; };
    btn.onclick = () => {
      if (window.pywebview && window.pywebview.api && window.pywebview.api.open_settings_overlay) {
        window.pywebview.api.open_settings_overlay();
      }
    };
    bar.appendChild(btn);
    return true;
  }
  return false;
})();
"""

SETTINGS_OVERLAY_JS = r"""
(function() {
  const existing = document.getElementById('tt-settings-backdrop');
  if (existing) { existing.remove(); return true; }

  const style = document.getElementById('tt-settings-style') || document.createElement('style');
  style.id = 'tt-settings-style';
  style.textContent = `
    #tt-settings-backdrop {
      position: fixed; inset: 0; z-index: 2147483647;
      background: rgba(15, 20, 25, 0.48); backdrop-filter: blur(4px);
      display: flex; align-items: center; justify-content: center;
      font-family: "Microsoft JhengHei UI", "Segoe UI", sans-serif;
    }
    #tt-settings-card {
      width: 440px; max-width: 92vw; max-height: 88vh; overflow-y: auto;
      background: #1e2227; color: #eef2f0; border: 1px solid rgba(255,255,255,0.12);
      border-radius: 14px; box-shadow: 0 20px 50px rgba(0,0,0,0.45);
      padding: 18px 20px 16px; box-sizing: border-box; font-size: 13px;
    }
    .tt-s-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; }
    .tt-s-title { font-size: 16px; font-weight: 700; display: flex; align-items: center; gap: 8px; }
    .tt-s-dot { width: 10px; height: 10px; border-radius: 50%; background: #2ECC87; }
    .tt-s-close {
      background: transparent !important; border: none !important; color: #9aa6a0 !important;
      font-size: 16px !important; line-height: 1 !important; cursor: pointer !important;
      width: 28px !important; height: 28px !important; min-width: 28px !important; min-height: 28px !important;
      padding: 0 !important; margin: 0 !important; flex-shrink: 0 !important;
      border-radius: 6px !important; display: flex !important;
      align-items: center !important; justify-content: center !important; box-sizing: border-box !important;
    }
    .tt-s-close:hover { background: rgba(255,255,255,0.12) !important; color: #fff !important; }
    .tt-s-sec {
      background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.07);
      border-radius: 10px; padding: 10px 12px; margin-bottom: 10px;
    }
    .tt-s-sec h4 { margin: 0 0 8px; font-size: 12px; color: #8fb8a6; font-weight: 600; letter-spacing: 0.4px; }
    .tt-s-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px 12px; }
    .tt-s-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin: 6px 0; }
    .tt-s-chk { display: flex; align-items: center; gap: 8px; cursor: pointer; user-select: none; color: #eef2f0; }
    #tt-settings-card input[type="checkbox"] {
      appearance: checkbox !important; -webkit-appearance: checkbox !important;
      accent-color: #2ECC87 !important; width: 16px !important; height: 16px !important;
      min-width: 16px !important; min-height: 16px !important;
      opacity: 1 !important; position: static !important; margin: 0 !important;
      display: inline-block !important; visibility: visible !important;
      border: 1px solid rgba(255,255,255,0.45) !important; cursor: pointer !important;
    }
    .tt-s-num {
      width: 72px; background: #14171a !important; color: #fff !important;
      border: 1px solid rgba(255,255,255,0.25) !important;
      border-radius: 6px; padding: 3px 6px; font-size: 13px;
      appearance: auto !important; -webkit-appearance: auto !important;
    }
    .tt-s-date {
      background: #14171a !important; color: #fff !important; color-scheme: dark;
      border: 1px solid rgba(255,255,255,0.25) !important;
      border-radius: 6px; padding: 3px 8px; font-size: 12.5px; cursor: pointer;
    }
    .tt-s-color-wrap { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
    .tt-s-color {
      width: 34px !important; height: 24px !important; border: 1px solid rgba(255,255,255,0.25) !important;
      border-radius: 4px; background: transparent; cursor: pointer; padding: 0;
      appearance: auto !important; -webkit-appearance: auto !important;
    }
    .tt-s-btn {
      background: rgba(255,255,255,0.08); color: #e5ece8; border: 1px solid rgba(255,255,255,0.12);
      border-radius: 6px; padding: 4px 10px; font-size: 12px; cursor: pointer;
    }
    .tt-s-btn:hover { background: rgba(255,255,255,0.15); }
    .tt-s-btn.active {
      background: rgba(46,204,135,0.22) !important;
      border-color: #2ECC87 !important;
      color: #6ff0b4 !important;
      font-weight: 600;
    }
    .tt-s-btn.primary { background: #2ECC87; color: #0e1a14; border-color: #2ECC87; font-weight: 600; }
    .tt-s-btn.primary:hover { background: #3ad994; }
    .tt-s-foot { display: flex; justify-content: space-between; margin-top: 12px; }
  `;
  if (!style.parentNode) (document.head || document.documentElement).appendChild(style);

  const backdrop = document.createElement('div');
  backdrop.id = 'tt-settings-backdrop';
  backdrop.innerHTML = `
    <div id="tt-settings-card">
      <div class="tt-s-head">
        <div class="tt-s-title"><span class="tt-s-dot"></span><span data-i18n="settings_title">TimeTree 小工具設定</span></div>
        <button class="tt-s-close" id="tt-s-x" title="Close (Esc)">✕</button>
      </div>

      <div class="tt-s-sec">
        <h4 data-i18n="sec_lang">語言 / Language</h4>
        <div class="tt-s-color-wrap">
          <button class="tt-s-btn" data-lang="zh-TW">繁體中文</button>
          <button class="tt-s-btn" data-lang="en">English</button>
          <button class="tt-s-btn" data-lang="ja">日本語</button>
          <button class="tt-s-btn" data-lang="ko">한국어</button>
          <button class="tt-s-btn" data-lang="es">Español</button>
          <button class="tt-s-btn" data-lang="de">Deutsch</button>
        </div>
      </div>

      <div class="tt-s-sec">
        <h4 data-i18n="sec_date">顯示日期</h4>
        <div class="tt-s-row">
          <div class="tt-s-color-wrap">
            <button class="tt-s-btn" data-dmode="today" data-i18n="mode_today">今天</button>
            <button class="tt-s-btn" data-dmode="tomorrow" data-i18n="mode_tomorrow">明天</button>
            <button class="tt-s-btn" data-dmode="custom" data-i18n="mode_custom">指定日期</button>
          </div>
          <input type="date" class="tt-s-date" id="tt-s-date">
        </div>
      </div>

      <div class="tt-s-sec">
        <h4 data-i18n="sec_display">顯示內容</h4>
        <div class="tt-s-grid">
          <label class="tt-s-chk"><input type="checkbox" data-k="show_creator"><span data-i18n="chk_creator">建立者名字 (XX-行程)</span></label>
          <label class="tt-s-chk"><input type="checkbox" data-k="show_time"><span data-i18n="chk_time">起訖時間</span></label>
          <label class="tt-s-chk"><input type="checkbox" data-k="show_all_day"><span data-i18n="chk_allday">全天行程</span></label>
          <label class="tt-s-chk"><input type="checkbox" data-k="show_count_line"><span data-i18n="chk_line2">第二行行程數</span></label>
          <label class="tt-s-chk"><input type="checkbox" data-k="show_borders"><span data-i18n="chk_borders">左右範圍邊線</span></label>
        </div>
      </div>

      <div class="tt-s-sec">
        <h4 data-i18n="sec_style">外觀與顏色</h4>
        <div class="tt-s-row">
          <span data-i18n="lbl_accent">邊線強調色</span>
          <div class="tt-s-color-wrap"><input type="color" class="tt-s-color" data-c="accent_color"></div>
        </div>
        <div class="tt-s-row">
          <span data-i18n="lbl_text">主行程字色</span>
          <div class="tt-s-color-wrap">
            <input type="color" class="tt-s-color" data-c="text_color">
            <button class="tt-s-btn" data-auto="text_color" data-i18n="btn_auto">自動</button>
          </div>
        </div>
        <div class="tt-s-row">
          <span data-i18n="lbl_subtext">副標題字色</span>
          <div class="tt-s-color-wrap">
            <input type="color" class="tt-s-color" data-c="subtext_color">
            <button class="tt-s-btn" data-auto="subtext_color" data-i18n="btn_auto">自動</button>
          </div>
        </div>
        <div class="tt-s-row">
          <span data-i18n="lbl_fontsize">字體大小 (pt)</span>
          <input type="number" class="tt-s-num" data-n="font_size" min="8.5" max="16" step="0.5">
        </div>
      </div>

      <div class="tt-s-sec">
        <h4 data-i18n="sec_pos">位置與尺寸</h4>
        <div class="tt-s-grid" style="margin-bottom:8px;">
          <label class="tt-s-chk"><input type="checkbox" data-k="taskbar_widget"><span data-i18n="chk_tb">顯示工作列行程條</span></label>
          <label class="tt-s-chk"><input type="checkbox" data-k="dock_to_tray"><span data-i18n="chk_dock">磁吸緊貼系統匣 ^</span></label>
          <label class="tt-s-chk"><input type="checkbox" data-k="auto_width"><span data-i18n="chk_autow">依最長行程自動加寬</span></label>
        </div>
        <div class="tt-s-row">
          <span data-i18n="lbl_basew">基礎寬度 (px)</span>
          <div class="tt-s-color-wrap">
            <input type="number" class="tt-s-num" data-n="taskbar_width" min="220" max="480" step="10">
            <button class="tt-s-btn" data-act="move_left" data-i18n="btn_left">移到左側</button>
            <button class="tt-s-btn" data-act="dock_tray" data-i18n="btn_tray">貼齊系統匣</button>
          </div>
        </div>
      </div>

      <div class="tt-s-sec">
        <h4 data-i18n="sec_sys">主視窗與系統</h4>
        <div class="tt-s-row">
          <span data-i18n="lbl_zoom">網頁縮放 (%)</span>
          <input type="number" class="tt-s-num" data-n="zoom_pct" min="80" max="150" step="5">
        </div>
        <div class="tt-s-grid" style="margin-top:6px;">
          <label class="tt-s-chk"><input type="checkbox" data-k="on_top"><span data-i18n="chk_ontop">視窗總是置頂</span></label>
          <label class="tt-s-chk"><input type="checkbox" data-k="autostart"><span data-i18n="chk_autostart">開機自動啟動</span></label>
        </div>
      </div>

      <div class="tt-s-foot">
        <button class="tt-s-btn" id="tt-s-reset" data-i18n="btn_reset">恢復預設值</button>
        <button class="tt-s-btn primary" id="tt-s-done" data-i18n="btn_done">完成</button>
      </div>
    </div>
  `;
  document.documentElement.appendChild(backdrop);

  const close = () => {
    document.removeEventListener('keydown', onKey);
    backdrop.remove();
  };
  const onKey = (e) => { if (e.key === 'Escape') close(); };
  document.addEventListener('keydown', onKey);
  backdrop.addEventListener('click', (e) => { if (e.target === backdrop) close(); });
  backdrop.querySelector('#tt-s-x').onclick = close;
  backdrop.querySelector('#tt-s-done').onclick = close;

  const api = window.pywebview && window.pywebview.api;
  function fill(s) {
    backdrop.querySelectorAll('input[data-k]').forEach(el => { el.checked = !!s[el.dataset.k]; });
    backdrop.querySelectorAll('input[data-c]').forEach(el => {
      const k = el.dataset.c;
      el.value = s[k] || s['default_' + k] || '#2ECC87';
    });
    backdrop.querySelector('input[data-n="font_size"]').value = s.font_size;
    backdrop.querySelector('input[data-n="taskbar_width"]').value = s.taskbar_width;
    backdrop.querySelector('input[data-n="zoom_pct"]').value = Math.round((s.zoom || 1.1) * 100);
    backdrop.querySelectorAll('button[data-act]').forEach(btn => {
      const act = btn.dataset.act;
      const isActive = (act === 'dock_tray' && s.position_mode === 'tray')
        || (act === 'move_left' && s.position_mode === 'left');
      btn.classList.toggle('active', isActive);
    });
    backdrop.querySelectorAll('button[data-dmode]').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.dmode === (s.display_date_mode || 'today'));
    });
    backdrop.querySelectorAll('button[data-lang]').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.lang === (s.language || 'zh-TW'));
    });
    if (s.i18n) {
      backdrop.querySelectorAll('[data-i18n]').forEach(el => {
        const k = el.dataset.i18n;
        if (s.i18n[k]) el.textContent = s.i18n[k];
      });
      const xBtn = backdrop.querySelector('#tt-s-x');
      if (xBtn && s.i18n.close_tip) xBtn.title = s.i18n.close_tip;
    }
    const dateInput = backdrop.querySelector('#tt-s-date');
    if (dateInput) dateInput.value = s.effective_date || '';
  }

  if (api) {
    api.get_settings().then(fill);
    backdrop.querySelectorAll('button[data-lang]').forEach(btn => {
      btn.onclick = () => api.update_settings({ language: btn.dataset.lang }).then(fill);
    });
    backdrop.querySelectorAll('button[data-dmode]').forEach(btn => {
      btn.onclick = () => {
        const mode = btn.dataset.dmode;
        const patch = { display_date_mode: mode };
        if (mode === 'custom') {
          const di = backdrop.querySelector('#tt-s-date');
          if (di && di.value) patch.custom_date = di.value;
        }
        api.update_settings(patch).then(fill);
      };
    });
    const dateInput = backdrop.querySelector('#tt-s-date');
    if (dateInput) {
      dateInput.onchange = (e) => {
        if (e.target.value) {
          api.update_settings({ display_date_mode: 'custom', custom_date: e.target.value }).then(fill);
        }
      };
    }
    backdrop.querySelectorAll('input[data-k]').forEach(el => {
      el.onchange = () => api.update_settings({ [el.dataset.k]: el.checked }).then(fill);
    });
    backdrop.querySelectorAll('input[data-c]').forEach(el => {
      el.oninput = () => api.update_settings({ [el.dataset.c]: el.value });
    });
    backdrop.querySelectorAll('button[data-auto]').forEach(btn => {
      btn.onclick = () => api.update_settings({ [btn.dataset.auto]: '' }).then(fill);
    });
    backdrop.querySelector('input[data-n="font_size"]').onchange = (e) => {
      const v = parseFloat(e.target.value);
      if (!isNaN(v)) api.update_settings({ font_size: v });
    };
    backdrop.querySelector('input[data-n="taskbar_width"]').onchange = (e) => {
      const v = parseInt(e.target.value, 10);
      if (!isNaN(v)) api.update_settings({ taskbar_width: v });
    };
    backdrop.querySelector('input[data-n="zoom_pct"]').onchange = (e) => {
      const v = parseInt(e.target.value, 10);
      if (!isNaN(v)) api.update_settings({ zoom: v / 100.0 });
    };
    backdrop.querySelectorAll('button[data-act]').forEach(btn => {
      btn.onclick = () => api.run_action(btn.dataset.act).then(fill);
    });
    backdrop.querySelector('#tt-s-reset').onclick = () => api.reset_settings().then(fill);
  }
  return true;
})();
"""

def ensure_single_instance():
    mutex = kernel32.CreateMutexW(None, False, "Local\\TimeTreeDesktopWidgetMutex_v1")
    last_error = kernel32.GetLastError()
    ERROR_ALREADY_EXISTS = 183
    if last_error == ERROR_ALREADY_EXISTS:
        ev = kernel32.OpenEventW(EVENT_MODIFY_STATE, False, TOGGLE_EVENT_NAME)
        if ev:
            kernel32.SetEvent(ev)
            kernel32.CloseHandle(ev)
            sys.exit(0)
        hwnd = user32.FindWindowW(None, APP_TITLE)
        if hwnd:
            user32.ShowWindow(hwnd, 5)
            user32.ShowWindow(hwnd, 9)
            user32.SetForegroundWindow(hwnd)
            sys.exit(0)
    return mutex


def get_work_area():
    rect = wintypes.RECT()
    user32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(rect), 0)
    return rect.left, rect.top, rect.right, rect.bottom


def get_taskbar_rect():
    hwnd = user32.FindWindowW("Shell_TrayWnd", None)
    if hwnd:
        r = wintypes.RECT()
        if user32.GetWindowRect(hwnd, ctypes.byref(r)) and (r.bottom - r.top) >= 24:
            return r.left, r.top, r.right, r.bottom
    left, top, right, bottom = get_work_area()
    screen = WinForms.Screen.PrimaryScreen.Bounds
    tb_h = max(40, screen.Bottom - bottom)
    return screen.Left, screen.Bottom - tb_h, screen.Right, screen.Bottom


def get_tray_notify_left():
    tray_hwnd = user32.FindWindowW("Shell_TrayWnd", None)
    if not tray_hwnd:
        return None
    notify_hwnd = user32.FindWindowExW(tray_hwnd, 0, "TrayNotifyWnd", None)
    if not notify_hwnd:
        return None
    r = wintypes.RECT()
    if user32.GetWindowRect(notify_hwnd, ctypes.byref(r)) and r.left > 0:
        return int(r.left)
    return None


def is_light_taskbar():
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
        ) as k:
            val, _ = winreg.QueryValueEx(k, "SystemUsesLightTheme")
            return bool(val)
    except Exception:
        return False


def is_fullscreen_active(own_pid: int) -> bool:
    try:
        fg = user32.GetForegroundWindow()
        if not fg:
            return False
        fg_pid = wintypes.DWORD(0)
        user32.GetWindowThreadProcessId(fg, ctypes.byref(fg_pid))
        if fg_pid.value == own_pid:
            return False
        shell_hwnd = user32.FindWindowW("Shell_TrayWnd", None)
        progman = user32.FindWindowW("Progman", None)
        if fg in (shell_hwnd, progman):
            return False
        r = wintypes.RECT()
        if not user32.GetWindowRect(fg, ctypes.byref(r)):
            return False
        sb = WinForms.Screen.PrimaryScreen.Bounds
        return (
            r.left <= sb.Left
            and r.top <= sb.Top
            and r.right >= sb.Right
            and r.bottom >= sb.Bottom
        )
    except Exception:
        return False


def create_icon_image(size=64):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pad = max(2, size // 16)
    radius = size // 4
    draw.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=radius,
        fill=(46, 204, 135, 255),
    )

    m = size // 4
    top_bar_h = max(4, size // 8)
    draw.rounded_rectangle(
        [m, m + top_bar_h // 2, size - m, size - m],
        radius=max(3, size // 14),
        outline=(255, 255, 255, 255),
        width=max(2, size // 16),
    )
    ring_w = max(2, size // 14)
    ring_h = max(4, size // 8)
    draw.rectangle([m + size // 10, m - ring_h // 3, m + size // 10 + ring_w, m + ring_h], fill=(255, 255, 255, 255))
    draw.rectangle([size - m - size // 10 - ring_w, m - ring_h // 3, size - m - size // 10, m + ring_h], fill=(255, 255, 255, 255))

    cx, cy = size // 2, size // 2 + size // 14
    arm = max(4, size // 9)
    thick = max(2, size // 16)
    draw.rectangle([cx - arm, cy - thick // 2, cx + arm, cy + thick // 2], fill=(255, 255, 255, 255))
    draw.rectangle([cx - thick // 2, cy - arm, cx + thick // 2, cy + arm], fill=(255, 255, 255, 255))

    return img


def ensure_ico_file():
    if not ICON_PATH.exists():
        ICON_PATH.parent.mkdir(parents=True, exist_ok=True)
        img = create_icon_image(256)
        img.save(ICON_PATH, format="ICO", sizes=[(256, 256), (64, 64), (32, 32), (16, 16)])


def load_config():
    APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
    WEBVIEW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    cfg = dict(DEFAULT_CONFIG)
    if CONFIG_PATH.exists():
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                cfg.update(data)
        except Exception:
            pass
    return cfg


def save_config(cfg):
    try:
        APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def get_autostart_command():
    if getattr(sys, "frozen", False):
        return f'"{Path(sys.executable).resolve()}"'
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    exe = str(pythonw if pythonw.exists() else Path(sys.executable))
    script = str(Path(__file__).resolve())
    return f'"{exe}" "{script}"'


def is_autostart_enabled():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_REG_PATH, 0, winreg.KEY_READ) as key:
            val, _ = winreg.QueryValueEx(key, APP_NAME)
            return bool(val)
    except FileNotFoundError:
        return False
    except Exception:
        return False


def set_autostart(enabled: bool):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_REG_PATH, 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, get_autostart_command())
            else:
                try:
                    winreg.DeleteValue(key, APP_NAME)
                except FileNotFoundError:
                    pass
    except Exception:
        pass


def parse_hex_color(hex_str: str, fallback: Drawing.Color) -> Drawing.Color:
    if not hex_str or not isinstance(hex_str, str):
        return fallback
    s = hex_str.strip().lstrip("#")
    if len(s) == 6:
        try:
            return Drawing.Color.FromArgb(int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
        except Exception:
            pass
    return fallback


def color_to_hex(c: Drawing.Color) -> str:
    return f"#{c.R:02X}{c.G:02X}{c.B:02X}"


def brighten_color(c: Drawing.Color, delta: int = 28) -> Drawing.Color:
    return Drawing.Color.FromArgb(min(255, c.R + delta), min(255, c.G + delta), min(255, c.B + delta))


def make_tool_window(hwnd: int, no_activate: bool = False):
    try:
        ex = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        flags = WS_EX_TOOLWINDOW | (WS_EX_NOACTIVATE if no_activate else 0)
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex | flags)
    except Exception:
        pass


class JsApi:
    def __init__(self, app: "TimeTreeWidgetsPanel"):
        self._app = app

    def on_events_changed(self):
        self._app.refresh_today_events()

    def open_settings_overlay(self):
        self._app.open_settings()

    def get_settings(self):
        return self._app.get_settings_payload()

    def update_settings(self, patch):
        if isinstance(patch, dict):
            self._app.apply_settings_patch(patch)
        return self._app.get_settings_payload()

    def reset_settings(self):
        self._app.reset_settings()
        return self._app.get_settings_payload()

    def run_action(self, name: str):
        if name == "move_left":
            self._app.move_taskbar_widget("left")
        elif name == "dock_tray":
            self._app.enable_dock_to_tray()
        return self._app.get_settings_payload()


class TimeTreeWidgetsPanel:
    def __init__(self):
        self.cfg = load_config()
        self.quitting = False
        self.window = None
        self.tray = None
        self.hotkey_thread_id = None
        self._toggle_event = None
        self._initialized = False
        self._last_sync_date = datetime.date.today()
        self._api = JsApi(self)

        # Live Taskbar Agenda Widget state
        self._tb_form = None
        self._tb_hit_form = None
        self._tb_embedded = False
        self._tb_parent_hwnd = 0
        self._tb_rel_x = 168
        self._tb_line1 = None
        self._tb_line2 = None
        self._tb_bar = None
        self._tb_end_bar = None
        self._tb_ctx_items = {}
        self._tb_keep_top_timer = None
        self._tb_dragging = False
        self._tb_drag_moved = False
        self._tb_drag_start_x = 0
        self._tb_drag_orig_x = 0
        self._today_status = "loading"
        self._today_raw_events = []
        self._today_events = []
        self._event_idx = 0
        self._pid = os.getpid()

        left, top, right, bottom = get_work_area()
        w = max(480, int(self.cfg.get("width", 860)))
        h = max(480, int(self.cfg.get("height", 680)))
        x = self.cfg.get("x")
        y = self.cfg.get("y")
        if x is None or y is None or x < left - 100 or x > right - 120 or y < top - 40 or y > bottom - 100:
            x = left + max(20, (right - left - w) // 2)
            y = top + max(20, (bottom - top - h) // 2)

        self.window = webview.create_window(
            title=APP_TITLE,
            url=TIMETREE_URL,
            js_api=self._api,
            x=int(x),
            y=int(y),
            width=int(w),
            height=int(h),
            min_size=(400, 480),
            resizable=True,
            frameless=False,
            hidden=True,
            on_top=bool(self.cfg.get("on_top", False)),
            text_select=True,
            zoomable=True,
        )
        self.window.events.closing += self._on_closing
        self.window.events.loaded += self._on_loaded

    @property
    def form(self):
        return getattr(self.window, "native", None)

    def _lang_dict(self) -> dict:
        lang = str(self.cfg.get("language", "zh-TW") or "zh-TW")
        return I18N.get(lang, I18N["zh-TW"])

    def _t(self, key: str, **kw) -> str:
        txt = self._lang_dict().get(key) or I18N["zh-TW"].get(key, key)
        return txt.format(**kw) if kw else txt

    def _ui(self, fn):
        f = self.form
        if f is None or f.IsDisposed:
            return
        try:
            if f.InvokeRequired:
                f.Invoke(Action(fn))
            else:
                fn()
        except Exception:
            pass

    def _capture_geometry(self):
        def grab():
            f = self.form
            if f is not None and not f.IsDisposed and f.WindowState == WinForms.FormWindowState.Normal:
                self.cfg["x"] = int(f.Location.X)
                self.cfg["y"] = int(f.Location.Y)
                self.cfg["width"] = int(f.Width)
                self.cfg["height"] = int(f.Height)
                save_config(self.cfg)

        self._ui(grab)

    # ------------------------------------------------------------------
    # Live Taskbar Agenda Widget (transparent, full taskbar height)
    # ------------------------------------------------------------------
    def _attach_to_taskbar_owner_ui(self, hitf, tbf):
        # On Windows 11 (XAML Islands taskbar), WS_CHILD + WS_EX_LAYERED is clipped behind
        # DesktopWindowContentBridge. Setting GWLP_HWNDPARENT = Shell_TrayWnd locks both
        # transparent top-level layers directly to the taskbar's Z-order band cleanly!
        tray_hwnd = user32.FindWindowW("Shell_TrayWnd", None)
        h_hit = hitf.Handle.ToInt64()
        h_txt = tbf.Handle.ToInt64()
        make_tool_window(h_hit, no_activate=True)
        make_tool_window(h_txt, no_activate=True)
        if tray_hwnd:
            user32.SetWindowLongPtrW(h_hit, GWLP_HWNDPARENT, tray_hwnd)
            user32.SetWindowLongPtrW(h_txt, GWLP_HWNDPARENT, tray_hwnd)
            user32.SetWindowPos(h_hit, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)
            user32.SetWindowPos(h_txt, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)
            self._tb_parent_hwnd = tray_hwnd
            self._tb_embedded = True
            return True
        self._tb_parent_hwnd = 0
        self._tb_embedded = False
        return False

    def _position_taskbar_widget_ui(self, rel_x: int):
        if self._tb_form is None or self._tb_form.IsDisposed:
            return
        tb_l, tb_t, tb_r, tb_b = get_taskbar_rect()
        tb_w = max(400, tb_r - tb_l)
        w = int(self._tb_form.Width)
        rel_x = max(4, min(tb_w - w - 4, int(rel_x)))
        self._tb_rel_x = rel_x
        pt = Drawing.Point(tb_l + rel_x, tb_t)
        if self._tb_hit_form is not None and not self._tb_hit_form.IsDisposed:
            self._tb_hit_form.Location = pt
        self._tb_form.Location = pt

    def _dock_next_to_tray_ui(self):
        if self._tb_form is None or self._tb_form.IsDisposed:
            return False
        notify_left = get_tray_notify_left()
        if notify_left is None:
            return False
        tb_l, _, _, _ = get_taskbar_rect()
        target_rel_x = (notify_left - tb_l) - int(self._tb_form.Width) - 8
        if abs(target_rel_x - self._tb_rel_x) >= 2:
            self._position_taskbar_widget_ui(target_rel_x)
        return True

    def _create_taskbar_widget_ui(self):
        if self._tb_form is not None and not self._tb_form.IsDisposed:
            return

        tb_left, tb_top, tb_right, tb_bottom = get_taskbar_rect()
        tb_h = max(40, tb_bottom - tb_top)
        tb_w = max(400, tb_right - tb_left)
        widget_h = tb_h
        widget_w = max(260, min(440, int(self.cfg.get("taskbar_width", 300))))

        notify_left = get_tray_notify_left() if bool(self.cfg.get("dock_to_tray", True)) else None
        if notify_left is not None:
            rel_x = max(4, min(tb_w - widget_w - 4, (notify_left - tb_left) - widget_w - 8))
        else:
            saved_x = self.cfg.get("taskbar_x")
            if saved_x is None:
                rel_x = 168
                if rel_x + widget_w > tb_w - 200:
                    rel_x = 12
            else:
                rel_x = max(4, min(tb_w - widget_w - 4, int(saved_x)))
        self._tb_rel_x = rel_x

        light = is_light_taskbar()
        key_color = Drawing.Color.FromArgb(242, 244, 246) if light else Drawing.Color.FromArgb(24, 26, 28)
        default_fg_main = Drawing.Color.FromArgb(18, 22, 26) if light else Drawing.Color.FromArgb(250, 252, 251)
        default_fg_sub = Drawing.Color.FromArgb(72, 82, 92) if light else Drawing.Color.FromArgb(188, 202, 196)
        fg_main = parse_hex_color(self.cfg.get("text_color", ""), default_fg_main)
        fg_sub = parse_hex_color(self.cfg.get("subtext_color", ""), default_fg_sub)
        accent_green = parse_hex_color(self.cfg.get("accent_color", "#2ECC87"), Drawing.Color.FromArgb(46, 204, 135))
        accent_hover = brighten_color(accent_green, 28)
        self._tb_accent = accent_green
        self._tb_accent_hover = accent_hover
        self._tb_end_bar_normal = Drawing.Color.FromArgb(145, 165, 156) if light else Drawing.Color.FromArgb(72, 92, 84)

        tbf = WinForms.Form()
        tbf.FormBorderStyle = getattr(WinForms.FormBorderStyle, "None")
        tbf.ShowInTaskbar = False
        tbf.StartPosition = WinForms.FormStartPosition.Manual
        tbf.BackColor = key_color
        tbf.TransparencyKey = key_color
        tbf.Opacity = 1.0
        tbf.Location = Drawing.Point(tb_left + rel_x, tb_top)
        tbf.Size = Drawing.Size(widget_w, widget_h)
        tbf.Cursor = WinForms.Cursors.Hand

        # Left green TimeTree start-boundary bar
        bar = WinForms.Panel()
        bar.Width = 4
        bar.Height = max(24, widget_h - 14)
        bar.Location = Drawing.Point(4, (widget_h - bar.Height) // 2)
        bar.BackColor = accent_green

        # Right end-boundary bar showing clearly where the widget interaction region ends
        end_bar = WinForms.Panel()
        end_bar.Width = 3
        end_bar.Height = max(24, widget_h - 14)
        end_bar.Location = Drawing.Point(widget_w - 7, (widget_h - end_bar.Height) // 2)
        end_bar.BackColor = Drawing.Color.FromArgb(145, 165, 156) if light else Drawing.Color.FromArgb(72, 92, 84)

        # Two-line compact agenda text vertically centered inside widget_h (DPI-safe for 48px/60px/72px taskbars)
        text_w = widget_w - 28
        h1 = max(22, int(round(widget_h * 0.50)))
        h2 = max(16, int(round(widget_h * 0.34)))
        top_pad = max(2, (widget_h - (h1 + h2)) // 2)

        line1 = WinForms.Label()
        line1.Text = "TimeTree 載入今日行程..."
        line1.Font = Drawing.Font("Microsoft JhengHei UI", 11.0, Drawing.FontStyle.Bold)
        line1.ForeColor = fg_main
        line1.BackColor = key_color
        line1.AutoSize = False
        line1.AutoEllipsis = True
        line1.TextAlign = Drawing.ContentAlignment.MiddleLeft
        line1.Location = Drawing.Point(14, top_pad)
        line1.Size = Drawing.Size(text_w, h1)
        line1.Cursor = WinForms.Cursors.Hand

        line2 = WinForms.Label()
        line2.Text = "雙擊展開視窗"
        line2.Font = Drawing.Font("Microsoft JhengHei UI", 8.5)
        line2.ForeColor = fg_sub
        line2.BackColor = key_color
        line2.AutoSize = False
        line2.AutoEllipsis = True
        line2.TextAlign = Drawing.ContentAlignment.MiddleLeft
        line2.Location = Drawing.Point(14, top_pad + h1)
        line2.Size = Drawing.Size(text_w, h2)
        line2.Cursor = WinForms.Cursors.Hand

        # Right-click context menu on taskbar widget
        ctx = WinForms.ContextMenuStrip()
        self._tb_ctx_items = {}

        def add_ctx_item(i18n_key, fn):
            item = WinForms.ToolStripMenuItem(self._t(i18n_key))
            item.Click += lambda s, e: fn()
            ctx.Items.Add(item)
            self._tb_ctx_items[i18n_key] = item

        add_ctx_item("m_settings", self.open_settings)
        add_ctx_item("m_sync", self.refresh_today_events)
        add_ctx_item("m_dock", self.enable_dock_to_tray)
        add_ctx_item("m_left", lambda: self.move_taskbar_widget("left"))
        add_ctx_item("m_right", lambda: self.move_taskbar_widget("right"))
        add_ctx_item("m_hide_tb", self.toggle_taskbar_widget)
        add_ctx_item("m_quit", self.quit_app)
        tbf.ContextMenuStrip = ctx
        line1.ContextMenuStrip = ctx
        line2.ContextMenuStrip = ctx

        # Invisible full-area hit-catcher layer behind _tb_form so wheel/click/drag work anywhere
        hitf = WinForms.Form()
        hitf.FormBorderStyle = getattr(WinForms.FormBorderStyle, "None")
        hitf.ShowInTaskbar = False
        hitf.StartPosition = WinForms.FormStartPosition.Manual
        hitf.BackColor = key_color
        hitf.Opacity = 0.01
        hitf.Location = Drawing.Point(tb_left + rel_x, tb_top)
        hitf.Size = Drawing.Size(widget_w, widget_h)
        hitf.Cursor = WinForms.Cursors.Hand
        hitf.ContextMenuStrip = ctx

        def on_enter(s, e):
            bar.BackColor = self._tb_accent_hover
            end_bar.BackColor = self._tb_accent

        def on_leave(s, e):
            if not self._tb_dragging:
                bar.BackColor = self._tb_accent
                end_bar.BackColor = self._tb_end_bar_normal

        def on_mouse_down(s, e):
            if e.Button == WinForms.MouseButtons.Left:
                self._tb_dragging = True
                self._tb_drag_moved = False
                self._tb_snapped_to_tray = False
                self._tb_drag_start_x = WinForms.Cursor.Position.X
                self._tb_drag_orig_x = self._tb_rel_x

        def on_mouse_move(s, e):
            if self._tb_dragging:
                dx = WinForms.Cursor.Position.X - self._tb_drag_start_x
                if abs(dx) > 5:
                    self._tb_drag_moved = True
                if self._tb_drag_moved:
                    raw_x = self._tb_drag_orig_x + dx
                    notify_left = get_tray_notify_left()
                    snapped = False
                    if notify_left is not None:
                        tb_l, _, _, _ = get_taskbar_rect()
                        dock_x = (notify_left - tb_l) - int(tbf.Width) - 8
                        if abs(raw_x - dock_x) <= 36:
                            raw_x = dock_x
                            snapped = True
                    self._tb_snapped_to_tray = snapped
                    end_bar.BackColor = self._tb_accent_hover if snapped else self._tb_accent
                    self._position_taskbar_widget_ui(raw_x)

        def on_mouse_up(s, e):
            if e.Button == WinForms.MouseButtons.Left and self._tb_dragging:
                self._tb_dragging = False
                if self._tb_drag_moved:
                    self.cfg["dock_to_tray"] = bool(getattr(self, "_tb_snapped_to_tray", False))
                    self.cfg["taskbar_x"] = int(self._tb_rel_x)
                    save_config(self.cfg)
                    if self.tray:
                        self.tray.update_menu()

        def on_mouse_double_click(s, e):
            if e.Button == WinForms.MouseButtons.Left:
                self.toggle_window()

        def on_mouse_wheel(s, e):
            if len(self._today_events) > 1:
                step = 1 if e.Delta < 0 else -1
                self._event_idx = (self._event_idx + step) % len(self._today_events)
                self._render_taskbar_text_ui()

        for ctrl in (hitf, tbf, bar, end_bar, line1, line2):
            ctrl.MouseEnter += on_enter
            ctrl.MouseLeave += on_leave
            ctrl.MouseDown += on_mouse_down
            ctrl.MouseMove += on_mouse_move
            ctrl.MouseUp += on_mouse_up
            ctrl.MouseDoubleClick += on_mouse_double_click
            ctrl.MouseWheel += on_mouse_wheel

        tbf.Controls.Add(bar)
        tbf.Controls.Add(end_bar)
        tbf.Controls.Add(line1)
        tbf.Controls.Add(line2)

        hitf.Show()
        tbf.Show()
        self._attach_to_taskbar_owner_ui(hitf, tbf)
        self._position_taskbar_widget_ui(rel_x)

        if not bool(self.cfg.get("taskbar_widget", True)):
            tbf.Hide()
            hitf.Hide()

        self._tb_hit_form = hitf
        self._tb_form = tbf
        self._tb_line1 = line1
        self._tb_line2 = line2
        self._tb_bar = bar
        self._tb_end_bar = end_bar
        self._apply_taskbar_style_ui()

        # Keep synced with Shell_TrayWnd (re-attach if Explorer restarts, auto-hide on fullscreen)
        keep_timer = WinForms.Timer()
        keep_timer.Interval = 900

        def maintain_taskbar_embed(s, e):
            if self._tb_form is None or self._tb_form.IsDisposed:
                return
            if not bool(self.cfg.get("taskbar_widget", True)) or is_fullscreen_active(self._pid):
                if self._tb_form.Visible:
                    self._tb_form.Hide()
                if self._tb_hit_form is not None and not self._tb_hit_form.IsDisposed and self._tb_hit_form.Visible:
                    self._tb_hit_form.Hide()
                return
            tray_hwnd = user32.FindWindowW("Shell_TrayWnd", None)
            if tray_hwnd and tray_hwnd != self._tb_parent_hwnd:
                self._attach_to_taskbar_owner_ui(self._tb_hit_form, self._tb_form)
                if bool(self.cfg.get("dock_to_tray", True)):
                    self._dock_next_to_tray_ui()
                else:
                    saved = self.cfg.get("taskbar_x")
                    if saved is not None:
                        self._position_taskbar_widget_ui(int(saved))
            elif bool(self.cfg.get("dock_to_tray", True)) and not self._tb_dragging:
                self._dock_next_to_tray_ui()
            if self._tb_hit_form is not None and not self._tb_hit_form.IsDisposed:
                if not self._tb_hit_form.Visible:
                    self._tb_hit_form.Show()
                if not self._tb_embedded:
                    user32.SetWindowPos(
                        self._tb_hit_form.Handle.ToInt64(), HWND_TOPMOST, 0, 0, 0, 0,
                        SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE,
                    )
            if not self._tb_form.Visible:
                self._tb_form.Show()
            if not self._tb_embedded:
                user32.SetWindowPos(
                    self._tb_form.Handle.ToInt64(), HWND_TOPMOST, 0, 0, 0, 0,
                    SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE,
                )

        keep_timer.Tick += maintain_taskbar_embed
        keep_timer.Start()
        self._tb_keep_top_timer = keep_timer

    def _format_today_events(self):
        show_creator = bool(self.cfg.get("show_creator", True))
        show_time = bool(self.cfg.get("show_time", True))
        show_all_day = bool(self.cfg.get("show_all_day", True))
        formatted = []
        for item in self._today_raw_events:
            if isinstance(item, dict):
                if item.get("isAllDay") and not show_all_day:
                    continue
                title = str(item.get("title") or "").strip()
                if not title:
                    continue
                creator = str(item.get("creator") or "").strip()
                time_str = self._t("all_day") if item.get("isAllDay") else str(item.get("time") or "").strip()
                text = f"{creator}-{title}" if (show_creator and creator) else title
                if show_time and time_str:
                    text = f"{text}  {time_str}"
                formatted.append(text)
            elif str(item).strip():
                formatted.append(str(item).strip())
        self._today_events = formatted
        if self._event_idx >= len(self._today_events):
            self._event_idx = 0

    def _apply_taskbar_style_ui(self):
        if self._tb_form is None or self._tb_form.IsDisposed or self._tb_line1 is None:
            return
        light = is_light_taskbar()
        default_fg_main = Drawing.Color.FromArgb(18, 22, 26) if light else Drawing.Color.FromArgb(250, 252, 251)
        default_fg_sub = Drawing.Color.FromArgb(72, 82, 92) if light else Drawing.Color.FromArgb(188, 202, 196)
        fg_main = parse_hex_color(self.cfg.get("text_color", ""), default_fg_main)
        fg_sub = parse_hex_color(self.cfg.get("subtext_color", ""), default_fg_sub)
        accent = parse_hex_color(self.cfg.get("accent_color", "#2ECC87"), Drawing.Color.FromArgb(46, 204, 135))
        self._tb_accent = accent
        self._tb_accent_hover = brighten_color(accent, 28)

        font_sz = max(8.5, min(16.0, float(self.cfg.get("font_size", 11.0))))
        sub_sz = max(7.5, round(font_sz - 2.5, 1))
        self._tb_line1.Font = Drawing.Font("Microsoft JhengHei UI", font_sz, Drawing.FontStyle.Bold)
        self._tb_line1.ForeColor = fg_main
        self._tb_line2.Font = Drawing.Font("Microsoft JhengHei UI", sub_sz)
        self._tb_line2.ForeColor = fg_sub

        has_events = bool(self._today_events)
        show_line2 = bool(self.cfg.get("show_count_line", True)) and not (self._today_status == "ok" and not has_events)
        self._tb_line2.Visible = show_line2
        widget_h = int(self._tb_form.Height)
        text_w = int(self._tb_form.Width) - 28
        if show_line2:
            h1 = max(22, int(round(widget_h * 0.50)))
            h2 = max(16, int(round(widget_h * 0.34)))
            top_pad = max(2, (widget_h - (h1 + h2)) // 2)
            self._tb_line1.Location = Drawing.Point(14, top_pad)
            self._tb_line1.Size = Drawing.Size(text_w, h1)
            self._tb_line2.Location = Drawing.Point(14, top_pad + h1)
            self._tb_line2.Size = Drawing.Size(text_w, h2)
        else:
            self._tb_line1.Location = Drawing.Point(14, 0)
            self._tb_line1.Size = Drawing.Size(text_w, widget_h)

        show_borders = bool(self.cfg.get("show_borders", True))
        if self._tb_bar is not None and not self._tb_bar.IsDisposed:
            self._tb_bar.BackColor = accent
            self._tb_bar.Visible = show_borders
        if self._tb_end_bar is not None and not self._tb_end_bar.IsDisposed:
            self._tb_end_bar.BackColor = self._tb_end_bar_normal
            self._tb_end_bar.Visible = show_borders

        self._sync_taskbar_width_ui()
        self._render_taskbar_text_ui()

    def _sync_taskbar_width_ui(self):
        if self._tb_form is None or self._tb_form.IsDisposed or self._tb_line1 is None:
            return
        tb_l, _, tb_r, _ = get_taskbar_rect()
        tb_w = max(400, tb_r - tb_l)
        base_w = max(220, min(480, int(self.cfg.get("taskbar_width", 300))))
        max_w = min(680, max(base_w, tb_w // 2))

        if bool(self.cfg.get("auto_width", True)):
            max_text_w = 0
            for ev in self._today_events:
                sz = WinForms.TextRenderer.MeasureText(ev, self._tb_line1.Font)
                if sz.Width > max_text_w:
                    max_text_w = int(sz.Width)
            target_w = max(base_w, min(max_w, max_text_w + 36))
        else:
            target_w = base_w

        if int(self._tb_form.Width) == target_w:
            return
        h = int(self._tb_form.Height)
        self._tb_form.Size = Drawing.Size(target_w, h)
        if self._tb_hit_form is not None and not self._tb_hit_form.IsDisposed:
            self._tb_hit_form.Size = Drawing.Size(target_w, h)
        text_w = target_w - 28
        self._tb_line1.Size = Drawing.Size(text_w, int(self._tb_line1.Height))
        self._tb_line2.Size = Drawing.Size(text_w, int(self._tb_line2.Height))
        if self._tb_end_bar is not None and not self._tb_end_bar.IsDisposed:
            self._tb_end_bar.Location = Drawing.Point(target_w - 7, int(self._tb_end_bar.Location.Y))

        if bool(self.cfg.get("dock_to_tray", True)) and self._dock_next_to_tray_ui():
            return
        self._position_taskbar_widget_ui(self._tb_rel_x)

    def _get_target_date(self) -> datetime.date:
        mode = str(self.cfg.get("display_date_mode", "today") or "today")
        if mode == "tomorrow":
            return datetime.date.today() + datetime.timedelta(days=1)
        if mode == "custom":
            raw = str(self.cfg.get("custom_date", "") or "").strip()
            try:
                return datetime.date.fromisoformat(raw)
            except ValueError:
                pass
        return datetime.date.today()

    def _get_target_date_prefix(self) -> str:
        mode = str(self.cfg.get("display_date_mode", "today") or "today")
        d = self._get_target_date()
        if mode == "today" or d == datetime.date.today():
            return self._t("prefix_today")
        if mode == "tomorrow" or d == datetime.date.today() + datetime.timedelta(days=1):
            return self._t("prefix_tomorrow", m=d.month, d=d.day)
        return f"{d.month}/{d.day}"

    def _render_taskbar_text_ui(self):
        if self._tb_line1 is None or self._tb_line1.IsDisposed:
            return
        prefix = self._get_target_date_prefix()
        d = self._get_target_date()
        if self._today_status == "login":
            self._tb_line1.Text = self._t("login_l1")
            self._tb_line2.Text = self._t("login_l2")
        elif self._today_status == "loading":
            self._tb_line1.Text = self._t("loading_l1", prefix=prefix)
            self._tb_line2.Text = self._t("loading_l2")
        elif self._today_status == "need_month":
            self._tb_line1.Text = self._t("need_month_l1", y=d.year, m=d.month)
            self._tb_line2.Text = self._t("need_month_l2", y=d.year, m=d.month)
        elif not self._today_events:
            self._tb_line1.Text = self._t("empty_l1", prefix=prefix)
            self._tb_line2.Text = ""
            self._tb_line2.Visible = False
            self._tb_line1.Location = Drawing.Point(14, 0)
            self._tb_line1.Size = Drawing.Size(int(self._tb_form.Width) - 28, int(self._tb_form.Height))
        else:
            show_line2 = bool(self.cfg.get("show_count_line", True))
            if self._tb_line2.Visible != show_line2:
                self._apply_taskbar_style_ui()
                return
            idx = self._event_idx % len(self._today_events)
            cur = self._today_events[idx]
            total = len(self._today_events)
            self._tb_line1.Text = cur
            if total == 1:
                self._tb_line2.Text = self._t("count_one", prefix=prefix)
            else:
                self._tb_line2.Text = self._t("count_many", prefix=prefix, total=total, idx=idx + 1)

    def refresh_today_events(self):
        def worker():
            try:
                if not self.window or self.quitting:
                    return
                target_iso = self._get_target_date().isoformat()
                js = EXTRACT_TODAY_EVENTS_JS.replace("__TARGET_ISO__", target_iso)
                raw = self.window.evaluate_js(js)
                if raw:
                    data = json.loads(raw) if isinstance(raw, str) else raw
                    status = data.get("status", "ok")
                    evts = data.get("events", [])
                    if isinstance(evts, list):
                        # If viewing another month in 'today' mode and today was already synced, keep today's events
                        mode = str(self.cfg.get("display_date_mode", "today") or "today")
                        if status == "need_month" and mode == "today" and self._today_status == "ok" and self._last_sync_date == datetime.date.today():
                            return
                        self._today_status = status
                        self._today_raw_events = evts
                        self._format_today_events()
                        if status == "ok":
                            self._last_sync_date = datetime.date.today()
                        self._ui(lambda: (self._sync_taskbar_width_ui(), self._render_taskbar_text_ui()))
            except Exception:
                pass

        threading.Thread(target=worker, daemon=True).start()

    def _install_event_watcher(self):
        try:
            if self.window and not self.quitting:
                self.window.evaluate_js(WATCH_EVENTS_JS)
                fab_js = (
                    SETTINGS_FAB_JS
                    .replace("__FAB_TITLE__", json.dumps(self._t("fab_title")))
                    .replace("__FAB_HTML__", json.dumps(self._t("fab_html")))
                )
                self.window.evaluate_js(fab_js)
        except Exception:
            pass

    def _events_poll_loop(self):
        # Quick settle checks during initial load (covers multi-calendar sync), then enter low-memory mode if hidden
        for delay in (2.0, 2.5, 3.5):
            if self.quitting:
                return
            time.sleep(delay)
            self._install_event_watcher()
            self.refresh_today_events()
        time.sleep(1.0)
        if not self.quitting and self.form is not None and not self.form.IsDisposed and not self.form.Visible:
            self._set_low_memory(True)
        ticks = 0
        while not self.quitting:
            for _ in range(30):
                if self.quitting:
                    return
                time.sleep(1.0)
            ticks += 1
            today = datetime.date.today()
            if today != self._last_sync_date:
                # Midnight rollover (including cross-month): reload if month changed, then sync
                prev_date = self._last_sync_date
                self._last_sync_date = today
                if today.month != prev_date.month or today.year != prev_date.year:
                    self.go_home()
                    time.sleep(4.5)
                    self._install_event_watcher()
                self.refresh_today_events()
            elif ticks % 6 == 0:
                self.refresh_today_events()

    def enable_dock_to_tray(self):
        self.cfg["dock_to_tray"] = True
        save_config(self.cfg)
        self._ui(self._dock_next_to_tray_ui)
        if self.tray:
            self.tray.update_menu()

    def toggle_dock_to_tray(self):
        new_val = not bool(self.cfg.get("dock_to_tray", True))
        self.cfg["dock_to_tray"] = new_val
        save_config(self.cfg)
        if new_val:
            self._ui(self._dock_next_to_tray_ui)
        if self.tray:
            self.tray.update_menu()

    def move_taskbar_widget(self, side: str):
        def do_move():
            if self._tb_form is None or self._tb_form.IsDisposed:
                return
            self.cfg["dock_to_tray"] = False
            l, t, r, b = get_taskbar_rect()
            tb_w = max(400, r - l)
            if side == "left":
                rel_x = 168
            else:
                rel_x = max(12, tb_w - self._tb_form.Width - 260)
            self._position_taskbar_widget_ui(rel_x)
            self.cfg["taskbar_x"] = int(self._tb_rel_x)
            save_config(self.cfg)
            if self.tray:
                self.tray.update_menu()

        self._ui(do_move)

    def toggle_taskbar_widget(self):
        new_val = not bool(self.cfg.get("taskbar_widget", True))
        self.cfg["taskbar_widget"] = new_val
        save_config(self.cfg)

        def do_vis():
            if self._tb_hit_form is not None and not self._tb_hit_form.IsDisposed:
                if new_val:
                    self._tb_hit_form.Show()
                else:
                    self._tb_hit_form.Hide()
            if self._tb_form is not None and not self._tb_form.IsDisposed:
                if new_val:
                    self._tb_form.Show()
                else:
                    self._tb_form.Hide()

        self._ui(do_vis)
        if self.tray:
            self.tray.update_menu()

    # ------------------------------------------------------------------
    # In-Browser Settings Overlay (reuses main TimeTree window, no extra OS window)
    # ------------------------------------------------------------------
    def get_settings_payload(self):
        light = is_light_taskbar()
        dock = bool(self.cfg.get("dock_to_tray", True))
        pos_mode = "tray" if dock else ("left" if int(self._tb_rel_x) <= 220 else "custom")
        return {
            "show_creator": bool(self.cfg.get("show_creator", True)),
            "show_time": bool(self.cfg.get("show_time", True)),
            "show_all_day": bool(self.cfg.get("show_all_day", True)),
            "show_count_line": bool(self.cfg.get("show_count_line", True)),
            "show_borders": bool(self.cfg.get("show_borders", True)),
            "accent_color": str(self.cfg.get("accent_color", "#2ECC87") or "#2ECC87"),
            "text_color": str(self.cfg.get("text_color", "")),
            "subtext_color": str(self.cfg.get("subtext_color", "")),
            "default_accent_color": "#2ECC87",
            "default_text_color": "#12161A" if light else "#FAFCFB",
            "default_subtext_color": "#48525C" if light else "#BCCAC4",
            "font_size": float(self.cfg.get("font_size", 11.0)),
            "taskbar_widget": bool(self.cfg.get("taskbar_widget", True)),
            "dock_to_tray": dock,
            "position_mode": pos_mode,
            "auto_width": bool(self.cfg.get("auto_width", True)),
            "taskbar_width": int(self.cfg.get("taskbar_width", 300)),
            "zoom": float(self.cfg.get("zoom", 1.10)),
            "on_top": bool(self.cfg.get("on_top", False)),
            "autostart": is_autostart_enabled(),
            "display_date_mode": str(self.cfg.get("display_date_mode", "today") or "today"),
            "custom_date": str(self.cfg.get("custom_date", "") or ""),
            "effective_date": self._get_target_date().isoformat(),
            "language": str(self.cfg.get("language", "zh-TW") or "zh-TW"),
            "i18n": self._lang_dict(),
        }

    def apply_settings_patch(self, patch: dict):
        date_changed = False
        lang_changed = False
        if "language" in patch and str(patch["language"]) in I18N:
            self.cfg["language"] = str(patch["language"])
            lang_changed = True
        if "display_date_mode" in patch:
            self.cfg["display_date_mode"] = str(patch["display_date_mode"] or "today")
            date_changed = True
        if "custom_date" in patch:
            self.cfg["custom_date"] = str(patch["custom_date"] or "")
            date_changed = True
        if "autostart" in patch:
            set_autostart(bool(patch["autostart"]))
        if "zoom" in patch:
            z = max(0.80, min(1.50, float(patch["zoom"])))
            self.apply_zoom(z)
        if "on_top" in patch:
            val = bool(patch["on_top"])
            self.cfg["on_top"] = val
            self._ui(lambda: setattr(self.form, "TopMost", val) if (self.form and not self.form.IsDisposed) else None)
        for k in (
            "show_creator", "show_time", "show_all_day", "show_count_line",
            "show_borders", "taskbar_widget", "dock_to_tray", "auto_width",
        ):
            if k in patch:
                self.cfg[k] = bool(patch[k])
        for k in ("accent_color", "text_color", "subtext_color"):
            if k in patch:
                self.cfg[k] = str(patch[k] or "")
        if "font_size" in patch:
            self.cfg["font_size"] = max(8.5, min(16.0, float(patch["font_size"])))
        if "taskbar_width" in patch:
            self.cfg["taskbar_width"] = max(220, min(480, int(patch["taskbar_width"])))

        save_config(self.cfg)
        self._format_today_events()

        def apply_ui():
            vis = bool(self.cfg.get("taskbar_widget", True))
            if self._tb_hit_form is not None and not self._tb_hit_form.IsDisposed:
                self._tb_hit_form.Show() if vis else self._tb_hit_form.Hide()
            if self._tb_form is not None and not self._tb_form.IsDisposed:
                self._tb_form.Show() if vis else self._tb_form.Hide()
            if bool(self.cfg.get("dock_to_tray", True)):
                self._dock_next_to_tray_ui()
            if lang_changed:
                for k, item in self._tb_ctx_items.items():
                    if not item.IsDisposed:
                        item.Text = self._t(k)
            self._apply_taskbar_style_ui()

        self._ui(apply_ui)
        if lang_changed:
            threading.Thread(target=self._install_event_watcher, daemon=True).start()
        if date_changed:
            self.refresh_today_events()
        if self.tray:
            self.tray.update_menu()

    def reset_settings(self):
        self.apply_settings_patch({
            k: DEFAULT_CONFIG[k]
            for k in (
                "show_creator", "show_time", "show_all_day", "show_count_line",
                "show_borders", "font_size", "accent_color", "text_color",
                "subtext_color", "taskbar_width", "auto_width", "dock_to_tray",
                "taskbar_widget", "zoom", "on_top",
                "display_date_mode", "custom_date",
            )
        })

    def open_settings(self):
        self.show_window()

        def inject():
            time.sleep(0.15)
            try:
                if self.window and not self.quitting:
                    self.window.evaluate_js(SETTINGS_OVERLAY_JS)
            except Exception:
                pass

        threading.Thread(target=inject, daemon=True).start()

    # ------------------------------------------------------------------
    # Standard Resizable Main Window Controls
    # ------------------------------------------------------------------
    def _ensure_initialized(self):
        def init_ui():
            if self._initialized:
                return
            self._initialized = True
            self._create_taskbar_widget_ui()

        self._ui(init_ui)

    def _set_low_memory(self, low: bool):
        def apply():
            f = self.form
            wv = getattr(f, "webview", None) if f is not None and not f.IsDisposed else None
            cwv = getattr(wv, "CoreWebView2", None) if wv is not None else None
            if cwv is not None and hasattr(cwv, "MemoryUsageTargetLevel"):
                try:
                    enum_t = type(cwv.MemoryUsageTargetLevel)
                    cwv.MemoryUsageTargetLevel = enum_t.Low if low else enum_t.Normal
                except Exception:
                    pass
            if low:
                try:
                    psapi.EmptyWorkingSet(kernel32.GetCurrentProcess())
                except Exception:
                    pass

        self._ui(apply)

    def show_window(self):
        self._set_low_memory(False)

        def do_show():
            f = self.form
            if f is not None and not f.IsDisposed:
                f.WindowState = WinForms.FormWindowState.Maximized
                f.Show()
                f.Activate()
                user32.SetForegroundWindow(f.Handle.ToInt64())

        self._ui(do_show)

    def hide_window(self):
        self._capture_geometry()
        self.refresh_today_events()

        def do_hide():
            f = self.form
            if f is not None and not f.IsDisposed:
                f.Hide()

        self._ui(do_hide)
        threading.Timer(0.6, lambda: None if self.quitting or (self.form and not self.form.IsDisposed and self.form.Visible) else self._set_low_memory(True)).start()

    def toggle_window(self):
        is_vis = [False]

        def check():
            f = self.form
            if f is not None and not f.IsDisposed:
                is_vis[0] = bool(f.Visible) and f.WindowState != WinForms.FormWindowState.Minimized

        self._ui(check)
        if is_vis[0]:
            self.hide_window()
        else:
            self.show_window()

    def toggle_on_top(self):
        new_val = not bool(self.cfg.get("on_top", False))
        self.cfg["on_top"] = new_val
        save_config(self.cfg)

        def do_pin():
            f = self.form
            if f is not None and not f.IsDisposed:
                f.TopMost = new_val

        self._ui(do_pin)
        if self.tray:
            self.tray.update_menu()

    def _on_closing(self):
        if self.quitting:
            self._capture_geometry()
            return True
        self.hide_window()
        return False

    def _on_loaded(self):
        self._ensure_initialized()
        self.apply_zoom(self.cfg.get("zoom", 1.10))
        threading.Timer(2.0, lambda: (self._install_event_watcher(), self.refresh_today_events())).start()

    def apply_zoom(self, zoom: float):
        self.cfg["zoom"] = float(zoom)
        save_config(self.cfg)

        def do_zoom():
            f = self.form
            wv = getattr(f, "webview", None) if f is not None else None
            if wv is not None:
                try:
                    wv.ZoomFactor = float(zoom)
                except Exception:
                    pass

        self._ui(do_zoom)
        if self.tray:
            self.tray.update_menu()

    def reload_page(self):
        def do_reload():
            f = self.form
            wv = getattr(f, "webview", None) if f is not None else None
            if wv is not None:
                try:
                    wv.Reload()
                    return
                except Exception:
                    pass
            try:
                self.window.evaluate_js("window.location.reload();")
            except Exception:
                pass

        self._ui(do_reload)

    def go_home(self):
        try:
            self.window.load_url(TIMETREE_URL)
        except Exception:
            pass

    def toggle_autostart(self):
        set_autostart(not is_autostart_enabled())
        if self.tray:
            self.tray.update_menu()

    def quit_app(self):
        self.quitting = True
        self._capture_geometry()

        def cleanup_ui():
            if self._tb_keep_top_timer is not None:
                self._tb_keep_top_timer.Stop()
            if self._tb_form is not None and not self._tb_form.IsDisposed:
                self._tb_form.Close()
            if self._tb_hit_form is not None and not self._tb_hit_form.IsDisposed:
                self._tb_hit_form.Close()

        self._ui(cleanup_ui)

        if self.hotkey_thread_id:
            user32.PostThreadMessageW(self.hotkey_thread_id, WM_QUIT, 0, 0)
        if self._toggle_event:
            kernel32.SetEvent(self._toggle_event)
        if self.tray:
            try:
                self.tray.stop()
            except Exception:
                pass
        try:
            self.window.destroy()
        except Exception:
            os._exit(0)

    def _hotkey_loop(self):
        self.hotkey_thread_id = kernel32.GetCurrentThreadId()
        reg1 = user32.RegisterHotKey(None, HOTKEY_ALT_W, MOD_ALT | MOD_NOREPEAT, ord("W"))
        reg2 = user32.RegisterHotKey(None, HOTKEY_CTRL_ALT_T, MOD_CONTROL | MOD_ALT | MOD_NOREPEAT, ord("T"))
        msg = wintypes.MSG()
        try:
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                if msg.message == WM_HOTKEY and msg.wParam in (HOTKEY_ALT_W, HOTKEY_CTRL_ALT_T):
                    self.toggle_window()
        finally:
            if reg1:
                user32.UnregisterHotKey(None, HOTKEY_ALT_W)
            if reg2:
                user32.UnregisterHotKey(None, HOTKEY_CTRL_ALT_T)

    def _ipc_toggle_loop(self):
        ev = kernel32.CreateEventW(None, False, False, TOGGLE_EVENT_NAME)
        if not ev:
            return
        self._toggle_event = ev
        try:
            while not self.quitting:
                res = kernel32.WaitForSingleObject(ev, INFINITE)
                if self.quitting:
                    break
                if res == WAIT_OBJECT_0:
                    self.toggle_window()
        finally:
            kernel32.CloseHandle(ev)
            self._toggle_event = None

    def _start_tray(self):
        def make_zoom_action(val):
            return lambda icon, item: self.apply_zoom(val)

        def make_zoom_checked(val):
            return lambda item: abs(float(self.cfg.get("zoom", 1.10)) - val) < 0.01

        menu = pystray.Menu(
            pystray.MenuItem(
                lambda item: self._t("m_toggle"),
                lambda icon, item: self.toggle_window(),
                default=True,
            ),
            pystray.MenuItem(lambda item: self._t("m_settings"), lambda icon, item: self.open_settings()),
            pystray.MenuItem(lambda item: self._t("m_sync"), lambda icon, item: self.refresh_today_events()),
            pystray.MenuItem(lambda item: self._t("m_home"), lambda icon, item: self.go_home()),
            pystray.MenuItem(lambda item: self._t("m_reload"), lambda icon, item: self.reload_page()),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                lambda item: self._t("m_show_tb"),
                lambda icon, item: self.toggle_taskbar_widget(),
                checked=lambda item: bool(self.cfg.get("taskbar_widget", True)),
            ),
            pystray.MenuItem(
                lambda item: self._t("m_dock"),
                lambda icon, item: self.toggle_dock_to_tray(),
                checked=lambda item: bool(self.cfg.get("dock_to_tray", True)),
            ),
            pystray.MenuItem(lambda item: self._t("m_left"), lambda icon, item: self.move_taskbar_widget("left")),
            pystray.MenuItem(lambda item: self._t("m_right"), lambda icon, item: self.move_taskbar_widget("right")),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                lambda item: self._t("m_ontop"),
                lambda icon, item: self.toggle_on_top(),
                checked=lambda item: bool(self.cfg.get("on_top", False)),
            ),
            pystray.MenuItem(
                lambda item: self._t("m_zoom"),
                pystray.Menu(
                    pystray.MenuItem("90%", make_zoom_action(0.90), checked=make_zoom_checked(0.90), radio=True),
                    pystray.MenuItem("100%", make_zoom_action(1.00), checked=make_zoom_checked(1.00), radio=True),
                    pystray.MenuItem("110%", make_zoom_action(1.10), checked=make_zoom_checked(1.10), radio=True),
                    pystray.MenuItem("120%", make_zoom_action(1.20), checked=make_zoom_checked(1.20), radio=True),
                    pystray.MenuItem("130%", make_zoom_action(1.30), checked=make_zoom_checked(1.30), radio=True),
                ),
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                lambda item: self._t("m_autostart"),
                lambda icon, item: self.toggle_autostart(),
                checked=lambda item: is_autostart_enabled(),
            ),
            pystray.MenuItem(lambda item: self._t("m_quit"), lambda icon, item: self.quit_app()),
        )

        self.tray = pystray.Icon(
            APP_NAME,
            create_icon_image(64),
            "TimeTree 工作列行程小工具 (Alt+W)",
            menu,
        )
        self.tray.run()

    def _on_started(self):
        self._ensure_initialized()
        threading.Thread(target=self._ipc_toggle_loop, daemon=True).start()
        threading.Thread(target=self._hotkey_loop, daemon=True).start()
        threading.Thread(target=self._events_poll_loop, daemon=True).start()
        threading.Thread(target=self._start_tray, daemon=True).start()

    def run(self):
        ensure_ico_file()
        webview.start(
            func=self._on_started,
            gui="edgechromium",
            private_mode=False,
            storage_path=str(WEBVIEW_DATA_DIR),
            icon=str(ICON_PATH),
        )


def main():
    _mutex = ensure_single_instance()
    app = TimeTreeWidgetsPanel()
    app.run()


if __name__ == "__main__":
    main()
