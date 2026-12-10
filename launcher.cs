using System;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;

internal static class Program
{
    private const uint EVENT_MODIFY_STATE = 0x0002;
    private const string TOGGLE_EVENT_NAME = "Local\\TimeTreeWidgetToggleEvent_v1";

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern IntPtr OpenEvent(uint dwDesiredAccess, bool bInheritHandle, string lpName);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool SetEvent(IntPtr hEvent);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr hObject);

    [STAThread]
    private static void Main()
    {
        IntPtr ev = OpenEvent(EVENT_MODIFY_STATE, false, TOGGLE_EVENT_NAME);
        if (ev != IntPtr.Zero)
        {
            SetEvent(ev);
            CloseHandle(ev);
            return;
        }

        string baseDir = AppDomain.CurrentDomain.BaseDirectory;
        string pythonw = Path.Combine(baseDir, ".venv", "Scripts", "pythonw.exe");
        string script = Path.Combine(baseDir, "app.py");

        if (!File.Exists(pythonw) || !File.Exists(script))
        {
            return;
        }

        ProcessStartInfo psi = new ProcessStartInfo();
        psi.FileName = pythonw;
        psi.Arguments = "\"" + script + "\"";
        psi.WorkingDirectory = baseDir;
        psi.UseShellExecute = false;
        psi.CreateNoWindow = true;
        Process.Start(psi);
    }
}
