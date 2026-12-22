<p align="center">
  <a href="README.md">🇹🇼 繁體中文</a> |
  <a href="README.en.md">🇺🇸 English</a> |
  <a href="README.ja.md">🇯🇵 日本語</a> |
  <a href="README.ko.md">🇰🇷 한국어</a> |
  <a href="README.es.md"><strong>🇪🇸 Español</strong></a> |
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

# Widget de TimeTree para escritorio y barra de tareas de Windows

Un widget ligero de TimeTree para Windows 10/11 basado en Microsoft Edge WebView2. Muestra **los eventos de hoy, el horario y el creador** directamente en la barra de tareas y permite hacer doble clic para abrir TimeTree y añadir o editar eventos al instante.

> **Privacidad**: Tu sesión de TimeTree y tus datos de calendario se guardan únicamente de forma local en `%LOCALAPPDATA%\TimeTreeWidget` y nunca se suben a servidores externos.

---

## Características principales

- **Barra de agenda transparente en la barra de tareas**
  - Fondo transparente y altura completa de la barra de tareas con formato `Autor-Evento  Inicio-Fin` (o `Todo el día`).
  - Se ensancha automáticamente para adaptarse al evento más largo del día sin cambiar de tamaño al desplazarte con la rueda.
  - **Rueda del ratón** sobre el widget para cambiar de evento; **doble clic** para mostrar u ocultar TimeTree; **arrastre horizontal** con **acoplamiento magnético y seguimiento automático** junto al icono `^` de la bandeja del sistema.
  - Se oculta automáticamente en pantalla completa; sincronización en tiempo real en segundo plano y actualización automática a medianoche y al cambiar de mes.
- **Panel de ajustes integrado en el navegador**
  - Ubicado en la parte inferior de la barra lateral derecha de TimeTree (también accesible con clic derecho en el widget o bandeja), con vista previa instantánea:
    - **Idioma**: Cambio en vivo entre **繁體中文 / English / 日本語 / 한국어 / Español / Deutsch**.
    - **Fecha mostrada**: Cambia entre Hoy / Mañana / Elegir fecha; navegar a otros meses nunca borra tu widget.
    - **Contenido visible**: Nombre del autor, hora de inicio y fin, eventos de todo el día, segunda línea de contador y bordes laterales.
    - **Apariencia y colores**: Color de acento, color de texto, color de subtítulo (selector nativo + Auto) y tamaño de fuente (`8.5–16 pt`).
    - **Posición y tamaño**: Mostrar/ocultar barra, acoplamiento magnético, autoajuste de ancho, ancho base y alineación rápida.
    - **Ventana y sistema**: Zoom web (`80–150%`), siempre visible, iniciar con Windows y restablecer valores predeterminados.
- **Bajo consumo de memoria y autorrecuperación**
  - Se inicia oculto en segundo plano; doble clic o `Alt + W` / `Ctrl + Alt + T` para abrir maximizado.
  - Activa el modo de baja memoria de WebView2 (`MemoryUsageTargetLevel.Low`) al minimizar y se recarga automáticamente al recuperar la conexión.

---

## Instalación

### Opción 1: Ejecutable portátil (Recomendado, sin Python)

1. Descarga **`TimeTreeWidget.exe`** desde la **[Última versión (Releases)](https://github.com/XSM-99/timetree-widget/releases/latest)**.
2. Haz doble clic en `TimeTreeWidget.exe` para iniciarlo (si Windows SmartScreen muestra un aviso la primera vez, haz clic en *Más información → Ejecutar de todas formas*).
3. Haz doble clic en el widget de la barra de tareas (o pulsa `Alt + W`) e inicia sesión en TimeTree una sola vez.

### Opción 2: Ejecutar desde el código fuente

```powershell
git clone https://github.com/XSM-99/timetree-widget.git
cd timetree-widget
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\pythonw.exe app.py
```
