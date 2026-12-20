// Windows' calls for one window, and the questions and changes winctl.ps1 makes of them. Windows PowerShell compiles
// this: C# 5.
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;

public static class Win32 {
  [StructLayout(LayoutKind.Sequential)]
  public struct Rect {
    public int Left, Top, Right, Bottom;
    public int Width { get { return Right - Left; } }
    public int Height { get { return Bottom - Top; } }
    public static Rect At(int x, int y, int width, int height) {
      return new Rect { Left = x, Top = y, Right = x + width, Bottom = y + height };
    }
    public bool Meets(Rect other) {
      return Left < other.Right && Right > other.Left && Top < other.Bottom && Bottom > other.Top;
    }
    public override string ToString() { return Left + " " + Top + " " + Width + " " + Height; }
  }
  [StructLayout(LayoutKind.Sequential)] struct Point { public int X, Y; }
  public delegate bool EnumProc(IntPtr window, IntPtr data);

  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern int GetSystemMetrics(int index);
  [DllImport("user32.dll")] public static extern bool IsWindow(IntPtr window);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr window);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr window);
  [DllImport("user32.dll")] public static extern bool IsZoomed(IntPtr window);
  [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr window, out Rect rect);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr window);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr window, int command);
  [DllImport("user32.dll", SetLastError = true)]
  public static extern bool SetWindowPos(IntPtr window, IntPtr after, int x, int y, int width, int height, uint flags);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr window, uint message, IntPtr w, IntPtr l);
  [DllImport("user32.dll", EntryPoint = "GetWindowLongW")]
  public static extern int GetWindowLong(IntPtr window, int index);
  [DllImport("user32.dll", EntryPoint = "SetWindowLongW")]
  public static extern int SetWindowLong(IntPtr window, int index, int value);
  [DllImport("user32.dll")] public static extern IntPtr GetAncestor(IntPtr window, uint which);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)]
  public static extern IntPtr GetPropW(IntPtr window, string name);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)]
  public static extern bool SetPropW(IntPtr window, string name, IntPtr value);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)]
  public static extern IntPtr FindWindowW(string className, string title);
  [DllImport("kernel32.dll")] public static extern uint GetTickCount();
  [DllImport("winmm.dll")] public static extern uint timeBeginPeriod(uint milliseconds);

  [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc callback, IntPtr data);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)]
  static extern int GetWindowText(IntPtr window, StringBuilder text, int size);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)]
  static extern int GetClassNameW(IntPtr window, StringBuilder text, int size);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr window, out uint process);
  [DllImport("user32.dll")] static extern bool AttachThreadInput(uint thread, uint to, bool attach);
  [DllImport("kernel32.dll")] static extern uint GetCurrentThreadId();
  [DllImport("user32.dll")] static extern IntPtr WindowFromPoint(Point point);
  [DllImport("user32.dll")]
  static extern bool SetLayeredWindowAttributes(IntPtr window, uint colour, byte alpha, uint flags);
  [DllImport("user32.dll")]
  static extern bool GetLayeredWindowAttributes(IntPtr window, out uint colour, out byte alpha, out uint flags);
  [DllImport("dwmapi.dll")]
  static extern int DwmGetWindowAttribute(IntPtr window, int attribute, out int value, int size);

  public const int Style = -16, ExStyle = -20;
  public const int DesktopLeft = 76, DesktopTop = 77; // of all monitors together
  public const int Minimize = 6, Maximize = 3, ShowNoActivate = 4, Restore = 9;
  public const uint CloseMessage = 0x0010;
  public const uint NoSize = 0x01, NoMove = 0x02, NoZOrder = 0x04, NoActivate = 0x10, FrameChanged = 0x20,
    MakeVisible = 0x40, NoSendChanging = 0x400;
  public static readonly IntPtr ToTop = IntPtr.Zero, ToBottom = (IntPtr)1,
    ToTopmost = (IntPtr)(-1), ToNotTopmost = (IntPtr)(-2);
  public const string ShownMark = "evshow-shown"; // a property of a window that was hidden and is shown now
  const int Topmost = 0x8, ToolWindow = 0x80, Layered = 0x80000;
  const uint UseAlpha = 2, Root = 2, RootOwner = 3;
  const int HiddenLeft = -6000;

  public static HashSet<IntPtr> Registered = new HashSet<IntPtr>(); // this session's windows: listed even while hidden

  public static Rect RectOf(IntPtr window) {
    Rect rect;
    GetWindowRect(window, out rect);
    return rect;
  }

  public static string Title(IntPtr window) {
    var text = new StringBuilder(512);
    GetWindowText(window, text, text.Capacity);
    return text.ToString();
  }

  public static string Class(IntPtr window) {
    var text = new StringBuilder(256);
    GetClassNameW(window, text, text.Capacity);
    return text.ToString();
  }

  public static uint ProcessOf(IntPtr window) {
    uint process;
    GetWindowThreadProcessId(window, out process);
    return process;
  }

  // every window with a title, top to bottom
  public static List<IntPtr> All() {
    var windows = new List<IntPtr>();
    EnumWindows((window, data) => {
      if ((IsWindowVisible(window) || Registered.Contains(window)) && Title(window).Length > 0) windows.Add(window);
      return true;
    }, IntPtr.Zero);
    return windows;
  }

  // ---- place and order ----------------------------------------------------------------------------------------------

  public static bool IsTopmost(IntPtr window) { return (GetWindowLong(window, ExStyle) & Topmost) != 0; }

  public static void MoveTo(IntPtr window, Rect place) {
    SetWindowPos(window, ToTop, place.Left, place.Top, place.Width, place.Height, NoZOrder | NoActivate | MakeVisible);
  }

  // place in the z-order only: no move, no size, no focus
  public static bool SetOrder(IntPtr window, IntPtr after, uint flags) {
    return SetWindowPos(window, after, 0, 0, 0, 0, NoSize | NoMove | NoActivate | flags);
  }

  static void WithInputOf(IntPtr window, Action action) {
    uint process, thread = GetWindowThreadProcessId(window, out process), mine = GetCurrentThreadId();
    AttachThreadInput(mine, thread, true);
    action();
    AttachThreadInput(mine, thread, false);
  }

  public static void TopmostWithItsInput(IntPtr window) {
    WithInputOf(window, () => SetOrder(window, ToTopmost, MakeVisible));
  }

  public static void ForegroundWithInputOf(IntPtr from, IntPtr to) {
    WithInputOf(from, () => SetForegroundWindow(to));
  }

  // what Windows says when a window does not take TOPMOST
  public static string TopmostReport(IntPtr window) {
    bool done = SetOrder(window, ToTopmost, MakeVisible);
    int error = Marshal.GetLastWin32Error();
    IntPtr front = GetForegroundWindow();
    return "SetWindowPos=" + done + " error " + error +
      ", style 0x" + GetWindowLong(window, Style).ToString("X") +
      " ex 0x" + GetWindowLong(window, ExStyle).ToString("X") +
      ", visible " + IsWindowVisible(window) + ", minimized " + IsIconic(window) +
      ", root owner " + GetAncestor(window, RootOwner).ToInt64() + ", pid " + ProcessOf(window) +
      "; foreground " + front.ToInt64() + " [" + Class(front) + "] '" + Title(front) + "' pid " + ProcessOf(front) +
      " ex 0x" + GetWindowLong(front, ExStyle).ToString("X");
  }

  // the window that really is on top at five points of this one: itself when nothing covers it there, none when
  // minimized
  public static IntPtr Cover(IntPtr window) {
    if (IsIconic(window)) return IntPtr.Zero;
    Rect rect = RectOf(window);
    double[] across = { 0.5, 0.25, 0.75, 0.25, 0.75 }, down = { 0.5, 0.3, 0.3, 0.75, 0.75 };
    for (int i = 0; i < across.Length; i++) {
      Point point;
      point.X = rect.Left + (int)(rect.Width * across[i]);
      point.Y = rect.Top + (int)(rect.Height * down[i]);
      IntPtr there = WindowFromPoint(point);
      if (there != IntPtr.Zero) there = GetAncestor(there, Root);
      if (there != window) return there;
    }
    return window;
  }

  // ---- hidden windows -----------------------------------------------------------------------------------------------
  // A hidden window is transparent (layered, alpha 0), a tool window (no taskbar button) and off the screen. It stays
  // WS_VISIBLE, so the app keeps loading: a SW_HIDE'd window never gets a frame, and an app that waits for one never
  // loads its title.

  public static bool OffScreen(IntPtr window) { return RectOf(window).Right <= HiddenLeft / 2; }

  static bool Transparent(IntPtr window) {
    uint colour, flags;
    byte alpha;
    return (GetWindowLong(window, ExStyle) & Layered) != 0 &&
      GetLayeredWindowAttributes(window, out colour, out alpha, out flags) && (flags & UseAlpha) != 0 && alpha == 0;
  }

  static bool Cloaked(IntPtr window) {
    const int DwmwaCloaked = 14;
    int value;
    DwmGetWindowAttribute(window, DwmwaCloaked, out value, sizeof(int));
    return value != 0;
  }

  // nothing of it can be on a monitor
  public static bool Invisible(IntPtr window) { return OffScreen(window) || Transparent(window); }

  public static bool HasNoTaskbarButton(IntPtr window) { return (GetWindowLong(window, ExStyle) & ToolWindow) != 0; }

  public static bool Hidden(IntPtr window) {
    return Registered.Contains(window) && HasNoTaskbarButton(window) && OffScreen(window) ||
      Transparent(window) || Cloaked(window);
  }

  // NoSendChanging moves the window in the kernel before its (busy) thread hears of it
  public static void MoveOffScreen(IntPtr window, uint flags) {
    SetWindowPos(window, IntPtr.Zero, HiddenLeft, 0, 0, 0, NoSize | NoZOrder | NoActivate | flags);
  }

  // Off the screen first: a ShowWindow that races the style change then shows the window out there. The style changes
  // wait for the window's thread, 30-140 ms while Firefox starts up. Returns what each step took.
  public static string Hide(IntPtr window) {
    var clock = System.Diagnostics.Stopwatch.StartNew();
    MoveOffScreen(window, NoSendChanging);
    long moved = clock.ElapsedMilliseconds;
    DeleteTab(window);
    SetWindowLong(window, ExStyle, GetWindowLong(window, ExStyle) | Layered | ToolWindow);
    long styled = clock.ElapsedMilliseconds;
    SetLayeredWindowAttributes(window, 0, 0, UseAlpha);
    long transparent = clock.ElapsedMilliseconds;
    if (!OffScreen(window)) MoveOffScreen(window, 0);
    return "pos " + moved + " style " + (styled - moved) + " attr " + (transparent - styled) +
      " repos " + (clock.ElapsedMilliseconds - transparent);
  }

  public static void Unhide(IntPtr window) {
    SetPropW(window, ShownMark, (IntPtr)1);
    int style = GetWindowLong(window, ExStyle);
    if ((style & Layered) != 0) SetLayeredWindowAttributes(window, 0, 255, UseAlpha);
    SetWindowLong(window, ExStyle, style & ~(Layered | ToolWindow));
    SetOrder(window, ToTop, NoZOrder | FrameChanged); // the changed style counts from here on
  }

  // The shell's own hook runs before ours, so a window created visible already has its taskbar button; without
  // DeleteTab the shell drops it about 1 s later and rebuilds the button with a visible animation.
  [ComImport, Guid("56FDF342-FD6D-11d0-958A-006097C9A090"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface ITaskbarList {
    void HrInit();
    void AddTab(IntPtr window);
    void DeleteTab(IntPtr window);
  }
  [ComImport, Guid("56FDF344-FD6D-11d0-958A-006097C9A090")] class TaskbarList { }
  static ITaskbarList taskbar;

  public static void DeleteTab(IntPtr window) {
    try {
      if (taskbar == null) {
        var list = (ITaskbarList)new TaskbarList();
        list.HrInit();
        taskbar = list;
      }
      taskbar.DeleteTab(window);
    } catch (Exception error) { // no taskbar (explorer is restarting): the window is hidden all the same
      Console.Error.WriteLine("winctl: no taskbar to take the button from: " + error.Message);
    }
  }
}
