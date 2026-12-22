<p align="center">
  <a href="README.md">🇹🇼 繁體中文</a> |
  <a href="README.en.md">🇺🇸 English</a> |
  <a href="README.ja.md">🇯🇵 日本語</a> |
  <a href="README.ko.md">🇰🇷 한국어</a> |
  <a href="README.es.md">🇪🇸 Español</a> |
  <a href="README.de.md"><strong>🇩🇪 Deutsch</strong></a>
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

# TimeTree Windows Desktop- & Taskleisten-Widget

Ein schlankes Windows 10/11 TimeTree-Widget auf Basis von Microsoft Edge WebView2. Es zeigt **die heutigen Termine, Uhrzeiten und den Ersteller** direkt in der Taskleiste an und öffnet TimeTree per Doppelklick zum sofortigen Hinzufügen oder Bearbeiten von Terminen.

> **Datenschutz**: Deine TimeTree-Anmeldedaten und Kalenderdaten werden ausschließlich lokal unter `%LOCALAPPDATA%\TimeTreeWidget` gespeichert und niemals an Drittserver übertragen.

---

## Hauptfunktionen

- **Transparente Terminleiste in der Taskleiste**
  - Volle Taskleistenhöhe und transparenter Hintergrund im Format `Name-Termin  Start-Ende` (oder `Ganztägig`).
  - Passt die Breite automatisch an den längsten Termin des Tages an, ohne beim Scrollen zu springen.
  - **Mausrad** über dem Widget zum Wechseln der Termine; **Doppelklick** zum Öffnen/Ausblenden von TimeTree; **horizontales Ziehen** mit **magnetischem Andocken & automatischem Mitwandern** neben dem `^`-Systemtray-Symbol.
  - Blendet sich bei Vollbild-Apps/Videos automatisch aus; Echtzeit-Synchronisierung im Hintergrund sowie automatische Aktualisierung um Mitternacht und beim Monatswechsel.
- **Integriertes Einstellungsmenü im Browser**
  - Direkt unten in der rechten TimeTree-Werkzeugleiste angedockt (auch per Rechtsklick auf Widget/Tray erreichbar), mit sofortiger Live-Vorschau:
    - **Sprache**: Live-Wechsel zwischen **繁體中文 / English / 日本語 / 한국어 / Español / Deutsch**.
    - **Anzeigedatum**: Wechsel zwischen Heute / Morgen / Datum wählen; das Blättern in andere Monate löscht das Widget nicht.
    - **Anzeigeinhalt**: Erstellername, Start-/Endzeit, ganztägige Termine, zweite Zeile (Anzahl) und seitliche Begrenzungen.
    - **Darstellung & Farben**: Akzentfarbe, Termin-Textfarbe, Untertitel-Farbe (Farbwähler + Auto) und Schriftgröße (`8.5–16 pt`).
    - **Position & Größe**: Taskleisten-Widget ein-/ausblenden, magnetisches Andocken, automatische Breite, Basisbreite und Schnellausrichtung.
    - **Fenster & System**: Web-Zoom (`80–150%`), immer im Vordergrund, mit Windows starten und Zurücksetzen.
- **Speicherschonend & selbstheilend**
  - Startet unsichtbar im Hintergrund; per Doppelklick oder `Alt + W` / `Ctrl + Alt + T` maximiert öffnen.
  - Nutzt WebView2 `MemoryUsageTargetLevel.Low` im minimierten Zustand und lädt nach einem Netzwerk-Reconnect automatisch neu.

---

## Installation

### Option 1: Portable EXE (Empfohlen, kein Python nötig)

1. Lade **`TimeTreeWidget.exe`** aus dem **[Neuesten Release](https://github.com/XSM-99/timetree-widget/releases/latest)** herunter.
2. Starte `TimeTreeWidget.exe` per Doppelklick (bei einer ersten Windows-SmartScreen-Meldung auf *Weitere Informationen → Trotzdem ausführen* klicken).
3. Doppelklicke auf das Taskleisten-Widget (oder drücke `Alt + W`) und melde dich einmalig bei TimeTree an.

### Option 2: Aus dem Quellcode starten

```powershell
git clone https://github.com/XSM-99/timetree-widget.git
cd timetree-widget
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\pythonw.exe app.py
```
