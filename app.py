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

    const now = new Date();
    const yyyy = now.getFullYear();
    const mm = String(now.getMonth() + 1).padStart(2, '0');
    const dd = String(now.getDate()).padStart(2, '0');
    const iso = `${yyyy}-${mm}-${dd}`;

    const cell = document.querySelector(`[data-drop-cell-date="${iso}"]`)
      || document.querySelector(`[data-date="${iso}"]`);

    if (!cell) {
      return JSON.stringify({ status: 'loading', date: iso, events: [] });
    }

    function dtToDateStr(dt, isAllDay) {
      if (!dt) return '';
      if (dt.isLuxonDateTime) {
        if (isAllDay) {
          const s = dt.toISO ? dt.toISO() : '';
          if (s && s.length >= 10) return s.slice(0, 10);
        }
        return `${dt.year}-${String(dt.month).padStart(2, '0')}-${String(dt.day).padStart(2, '0')}`;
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

    // Locate TimeTree's calendar events array directly from React fiber (zero layout reflow).
    // Prioritize non-day-number buttons (event bars rendered after the 35-42 day cells).
    let rawEvents = null;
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

    if (!rawEvents) {
      return JSON.stringify({ status: 'loading', date: iso, events: [] });
    }

    // Build creator-name lookup from React Query cache (calendar_users + sqlite events)
    const userByCalAndId = {};
    const userById = {};
    const authorByEventId = {};
    try {
      const fkRoot = Object.keys(cell).find(k => k.startsWith('__reactFiber'));
      let rf = fkRoot ? cell[fkRoot] : null;
      let qc = null;
      for (let d = 0; d < 80 && rf; d++, rf = rf.return) {
        const rp = rf.memoizedProps;
        if (rp && rp.client && typeof rp.client.getQueryCache === 'function') {
          qc = rp.client.getQueryCache();
          break;
        }
      }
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
      const titled = creator ? `${creator}-${title}` : title;
      const full = `${titled}  ${timeLabel}`;
      const uniq = rawId + '|' + full;
      if (!seen.has(uniq)) {
        seen.add(uniq);
        todayItems.push({ isAllDay, sortKey, text: full });
      }
    }

    todayItems.sort((a, b) => {
      if (a.isAllDay !== b.isAllDay) return a.isAllDay ? -1 : 1;
      return a.sortKey.localeCompare(b.sortKey);
    });

    return JSON.stringify({ status: 'ok', date: iso, events: todayItems.map(x => x.text).slice(0, 15) });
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
        self._tb_end_bar = None
        self._tb_keep_top_timer = None
        self._tb_dragging = False
        self._tb_drag_moved = False
        self._tb_drag_start_x = 0
        self._tb_drag_orig_x = 0
        self._today_status = "loading"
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
        fg_main = Drawing.Color.FromArgb(18, 22, 26) if light else Drawing.Color.FromArgb(250, 252, 251)
        fg_sub = Drawing.Color.FromArgb(72, 82, 92) if light else Drawing.Color.FromArgb(188, 202, 196)
        accent_green = Drawing.Color.FromArgb(46, 204, 135)
        accent_hover = Drawing.Color.FromArgb(72, 232, 160)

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

        def add_ctx_item(label, fn):
            item = WinForms.ToolStripMenuItem(label)
            item.Click += lambda s, e: fn()
            ctx.Items.Add(item)

        add_ctx_item("立即更新今日行程", self.refresh_today_events)
        add_ctx_item("緊貼系統匣左側（自動跟隨）", self.enable_dock_to_tray)
        add_ctx_item("移到工作列左側", lambda: self.move_taskbar_widget("left"))
        add_ctx_item("移到工作列右側", lambda: self.move_taskbar_widget("right"))
        add_ctx_item("隱藏工作列行程條", self.toggle_taskbar_widget)
        add_ctx_item("結束小工具", self.quit_app)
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

        end_bar_normal = end_bar.BackColor

        def on_enter(s, e):
            bar.BackColor = accent_hover
            end_bar.BackColor = accent_green

        def on_leave(s, e):
            if not self._tb_dragging:
                bar.BackColor = accent_green
                end_bar.BackColor = end_bar_normal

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
                    end_bar.BackColor = accent_hover if snapped else accent_green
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
        self._tb_end_bar = end_bar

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

    def _sync_taskbar_width_ui(self):
        if self._tb_form is None or self._tb_form.IsDisposed or self._tb_line1 is None:
            return
        tb_l, _, tb_r, _ = get_taskbar_rect()
        tb_w = max(400, tb_r - tb_l)
        base_w = max(260, min(440, int(self.cfg.get("taskbar_width", 300))))
        max_w = min(680, max(base_w, tb_w // 2))

        max_text_w = 0
        for ev in self._today_events:
            sz = WinForms.TextRenderer.MeasureText(ev, self._tb_line1.Font)
            if sz.Width > max_text_w:
                max_text_w = int(sz.Width)
        target_w = max(base_w, min(max_w, max_text_w + 36))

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

    def _render_taskbar_text_ui(self):
        if self._tb_line1 is None or self._tb_line1.IsDisposed:
            return
        if self._today_status == "login":
            self._tb_line1.Text = "TimeTree 請點此登入"
            self._tb_line2.Text = "登入後顯示今日行程"
        elif self._today_status == "loading":
            self._tb_line1.Text = "TimeTree 同步今日行程..."
            self._tb_line2.Text = "雙擊展開視窗"
        elif not self._today_events:
            self._tb_line1.Text = "今天無行程"
            self._tb_line2.Text = "雙擊開啟 TimeTree"
        else:
            idx = self._event_idx % len(self._today_events)
            cur = self._today_events[idx]
            total = len(self._today_events)
            self._tb_line1.Text = cur
            if total == 1:
                self._tb_line2.Text = "今日 1 個行程"
            else:
                self._tb_line2.Text = f"今日 {total} 個行程 ({idx + 1}/{total}) ⇅"

    def refresh_today_events(self):
        def worker():
            try:
                if not self.window or self.quitting:
                    return
                raw = self.window.evaluate_js(EXTRACT_TODAY_EVENTS_JS)
                if raw:
                    data = json.loads(raw) if isinstance(raw, str) else raw
                    status = data.get("status", "ok")
                    evts = data.get("events", [])
                    if isinstance(evts, list):
                        self._today_status = status
                        self._today_events = [str(x) for x in evts if str(x).strip()]
                        if self._event_idx >= len(self._today_events):
                            self._event_idx = 0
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
                "顯示 / 隱藏視窗 (Alt+W)",
                lambda icon, item: self.toggle_window(),
                default=True,
            ),
            pystray.MenuItem("立即同步工作列今日行程", lambda icon, item: self.refresh_today_events()),
            pystray.MenuItem("回到行事曆首頁", lambda icon, item: self.go_home()),
            pystray.MenuItem("重新整理", lambda icon, item: self.reload_page()),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                "顯示工作列今日行程小工具",
                lambda icon, item: self.toggle_taskbar_widget(),
                checked=lambda item: bool(self.cfg.get("taskbar_widget", True)),
            ),
            pystray.MenuItem(
                "緊貼系統匣左側（自動跟隨）",
                lambda icon, item: self.toggle_dock_to_tray(),
                checked=lambda item: bool(self.cfg.get("dock_to_tray", True)),
            ),
            pystray.MenuItem("工作列行程條移到左側", lambda icon, item: self.move_taskbar_widget("left")),
            pystray.MenuItem("工作列行程條移到右側", lambda icon, item: self.move_taskbar_widget("right")),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                "視窗總是置頂",
                lambda icon, item: self.toggle_on_top(),
                checked=lambda item: bool(self.cfg.get("on_top", False)),
            ),
            pystray.MenuItem(
                "畫面縮放",
                pystray.Menu(
                    pystray.MenuItem("90%", make_zoom_action(0.90), checked=make_zoom_checked(0.90), radio=True),
                    pystray.MenuItem("100%", make_zoom_action(1.00), checked=make_zoom_checked(1.00), radio=True),
                    pystray.MenuItem("110% (推薦)", make_zoom_action(1.10), checked=make_zoom_checked(1.10), radio=True),
                    pystray.MenuItem("120%", make_zoom_action(1.20), checked=make_zoom_checked(1.20), radio=True),
                    pystray.MenuItem("130%", make_zoom_action(1.30), checked=make_zoom_checked(1.30), radio=True),
                ),
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                "開機自動啟動",
                lambda icon, item: self.toggle_autostart(),
                checked=lambda item: is_autostart_enabled(),
            ),
            pystray.MenuItem("結束小工具", lambda icon, item: self.quit_app()),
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
