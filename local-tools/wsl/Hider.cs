// What keeps a window hidden: Windows' own window events, no polling. Compiled together with Win32.cs; C# 5.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Reflection;
using System.Text;
using System.Threading;

// Hooks for window events, delivered to this thread while it is in Pump.
public class WindowEvents {
  public const uint Foreground = 0x0003, Create = 0x8000, Show = 0x8002, Reorder = 0x8004, LocationChange = 0x800B,
    NameChange = 0x800C;
  public const uint AnyProcess = 0;

  public delegate void Handler(IntPtr hook, uint kind, IntPtr window, int item, int child, uint thread, uint time);
  [StructLayout(LayoutKind.Sequential)]
  struct Message { public IntPtr Window; public uint Number; public IntPtr W, L; public uint Time; public int X, Y; }
  [DllImport("user32.dll")]
  static extern IntPtr SetWinEventHook(uint first, uint last, IntPtr module, Handler handler, uint process,
    uint thread, uint flags);
  [DllImport("user32.dll")] static extern bool UnhookWinEvent(IntPtr hook);
  [DllImport("user32.dll")] static extern int GetMessage(out Message message, IntPtr window, uint first, uint last);
  [DllImport("user32.dll")] static extern bool TranslateMessage(ref Message message);
  [DllImport("user32.dll")] static extern IntPtr DispatchMessage(ref Message message);
  [DllImport("user32.dll")]
  static extern UIntPtr SetTimer(IntPtr window, UIntPtr id, uint milliseconds, IntPtr callback);

  const uint SkipOwnProcess = 0x0002;
  readonly Handler handler; // held here: Windows keeps no reference, and a collected delegate would crash
  readonly List<IntPtr> hooks = new List<IntPtr>();

  public WindowEvents(Handler handler) { this.handler = handler; }

  public bool Hook(uint first, uint last, uint process) {
    IntPtr hook = SetWinEventHook(first, last, IntPtr.Zero, handler, process, 0, SkipOwnProcess);
    if (hook != IntPtr.Zero) hooks.Add(hook);
    return hook != IntPtr.Zero;
  }

  // handles events while goOn holds; the timer only wakes GetMessage so that goOn is asked again
  public void Pump(uint wakeEvery, Func<bool> goOn) {
    SetTimer(IntPtr.Zero, UIntPtr.Zero, wakeEvery, IntPtr.Zero);
    Message message;
    while (goOn() && GetMessage(out message, IntPtr.Zero, 0, 0) > 0) {
      TranslateMessage(ref message);
      DispatchMessage(ref message);
    }
  }

  public void Unhook() {
    foreach (IntPtr hook in hooks) UnhookWinEvent(hook);
    hooks.Clear();
  }
}

// Which processes belong to a launched app: the launched one and its descendants, and every process that runs a
// program under the app's folder, or with one of its names when there is no folder: Firefox and Terminal hand a
// window to a running process.
public class AppFamily {
  [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
  struct ProcessEntry {
    public uint Size, Usage, Process;
    public IntPtr Heap;
    public uint Module, Threads, Parent;
    public int Priority;
    public uint Flags;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 260)] public string Program;
  }
  [DllImport("kernel32.dll")] static extern IntPtr CreateToolhelp32Snapshot(uint flags, uint process);
  [DllImport("kernel32.dll", CharSet = CharSet.Unicode)]
  static extern bool Process32FirstW(IntPtr snapshot, ref ProcessEntry entry);
  [DllImport("kernel32.dll", CharSet = CharSet.Unicode)]
  static extern bool Process32NextW(IntPtr snapshot, ref ProcessEntry entry);
  [DllImport("kernel32.dll")] static extern IntPtr OpenProcess(uint access, bool inherit, uint process);
  [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr handle);
  [DllImport("kernel32.dll", CharSet = CharSet.Unicode)]
  static extern bool QueryFullProcessImageName(IntPtr process, uint flags, StringBuilder path, ref int size);

  readonly string folder; // lower case, ending in a backslash, or ""
  readonly string[] names;
  readonly Dictionary<uint, bool> known = new Dictionary<uint, bool>();
  long launched; // read and written across threads: the launch has its own

  public AppFamily(string folder, string[] names) {
    this.folder = folder;
    this.names = names;
    if (folder.Length > 0) return;
    foreach (string name in names)
      foreach (Process process in Process.GetProcessesByName(name)) using (process) known[(uint)process.Id] = true;
  }

  public void Launched(uint process) { Interlocked.Exchange(ref launched, process); }

  bool IsLaunched(uint process) { return process != 0 && process == Interlocked.Read(ref launched); }

  public bool Has(uint process) {
    bool member;
    if (known.TryGetValue(process, out member)) return member;
    return known[process] = IsLaunched(process) || RunsItsProgram(process) || DescendsFromIt(process);
  }

  static string ProgramOf(uint process) {
    const uint QueryLimitedInformation = 0x1000;
    IntPtr handle = OpenProcess(QueryLimitedInformation, false, process);
    if (handle == IntPtr.Zero) return "";
    var path = new StringBuilder(1024);
    int size = path.Capacity;
    bool found = QueryFullProcessImageName(handle, 0, path, ref size);
    CloseHandle(handle);
    return found ? path.ToString() : "";
  }

  bool RunsItsProgram(uint process) {
    string program = ProgramOf(process);
    if (folder.Length > 0) return program.ToLowerInvariant().StartsWith(folder);
    string name = Path.GetFileNameWithoutExtension(program);
    return Array.Exists(names, known => string.Equals(name, known, StringComparison.OrdinalIgnoreCase));
  }

  static Dictionary<uint, uint> Parents() {
    const uint Processes = 2;
    var parents = new Dictionary<uint, uint>();
    IntPtr snapshot = CreateToolhelp32Snapshot(Processes, 0);
    if (snapshot == (IntPtr)(-1)) return parents;
    var entry = new ProcessEntry();
    entry.Size = (uint)Marshal.SizeOf(typeof(ProcessEntry));
    for (bool more = Process32FirstW(snapshot, ref entry); more; more = Process32NextW(snapshot, ref entry))
      parents[entry.Process] = entry.Parent;
    CloseHandle(snapshot);
    return parents;
  }

  bool DescendsFromIt(uint process) {
    const int Deepest = 16; // Windows reuses process numbers, so a chain of parents can loop
    var parents = Parents();
    for (int i = 0; i < Deepest; i++) {
      if (IsLaunched(process)) return true;
      if (!parents.TryGetValue(process, out process)) return false;
    }
    return false;
  }
}

// Launches an app and hides every new window of it from the window's CREATE event on, until one has loaded the wanted
// title.
public class Hider {
  public enum Outcome { Loaded, TimedOut, NoHook, NoLaunch }

  // times in ms since the launch; -1: not yet
  public class HiddenWindow {
    public long Created, VisibleAtCreate = -1, Shown = -1, Gone = -1;
    public string Times { get { return Created + " " + (Gone < 0 ? "?" : Gone.ToString()); } }
    // from the first moment it was visible to the moment it was hidden: the longest a frame of it can have been on
    // screen
    public string Exposure {
      get {
        long visible = VisibleAtCreate >= 0 ? VisibleAtCreate : Shown;
        return Gone < 0 || visible < 0 ? Times : visible + " " + Math.Max(visible, Gone);
      }
    }
  }

  const string DialogClass = "#32770";
  const int Caption = 0x00C00000;

  public readonly Dictionary<IntPtr, HiddenWindow> Windows = new Dictionary<IntPtr, HiddenWindow>();
  public readonly List<IntPtr> Dialogs = new List<IntPtr>(); // the app asks something instead of opening
  public readonly List<string> Log = new List<string>();
  public IntPtr InFront;
  public int GivenBack, MovedBack;
  public string LaunchError;

  readonly AppFamily family;
  readonly string want;
  readonly Stopwatch clock = new Stopwatch();
  uint launchTick;
  volatile bool done;
  int hiding; // windows whose hide has not finished

  public Hider(AppFamily family, string want) {
    this.family = family;
    this.want = want;
  }

  void Say(string line) { lock (Log) Log.Add(line); }

  long SinceLaunch(uint tick) { return (long)(tick - launchTick); }

  static bool IsAppWindow(IntPtr window) { // not a tooltip or a popup
    return (Win32.GetWindowLong(window, Win32.Style) & Caption) == Caption;
  }

  bool Loaded(string title) { return title.IndexOf(want, StringComparison.OrdinalIgnoreCase) >= 0; }

  void OnEvent(IntPtr hook, uint kind, IntPtr window, int item, int child, uint thread, uint time) {
    if (item != 0 || child != 0 || window == IntPtr.Zero) return;
    HiddenWindow known;
    if (Windows.TryGetValue(window, out known)) OnHidden(kind, window, known, time);
    else if (kind == WindowEvents.Create || kind == WindowEvents.Show) OnNew(kind, window, time);
  }

  // the app works on a window that is hidden already
  void OnHidden(uint kind, IntPtr window, HiddenWindow known, uint time) {
    switch (kind) {
      case WindowEvents.Show:
        if (known.Shown < 0) known.Shown = SinceLaunch(time);
        Win32.Hide(window);
        break;
      case WindowEvents.LocationChange: // Firefox puts its window back on screen about 1 s in
        if (Win32.OffScreen(window)) break;
        Win32.MoveOffScreen(window, 0);
        MovedBack++;
        break;
      case WindowEvents.Foreground:
        if (InFront == IntPtr.Zero || InFront == window) break;
        Win32.SetForegroundWindow(InFront);
        GivenBack++;
        break;
      case WindowEvents.NameChange:
        string title = Win32.Title(window);
        Say("event NAMECHANGE " + window.ToInt64() + " at-ms " + clock.ElapsedMilliseconds +
          " vis " + Win32.IsWindowVisible(window) + " title " + title);
        if (Loaded(title)) done = true;
        break;
    }
  }

  void OnNew(uint kind, IntPtr window, uint time) {
    const uint Root = 2;
    if (Win32.GetAncestor(window, Root) != window || !IsAppWindow(window)) return;
    if (!family.Has(Win32.ProcessOf(window))) return;
    var found = new HiddenWindow();
    found.Created = SinceLaunch(time);
    bool visible = Win32.IsWindowVisible(window);
    if (visible) found.VisibleAtCreate = found.Created;
    Windows[window] = found;
    if (Win32.Class(window) == DialogClass) {
      Dialogs.Add(window);
      done = true;
    }
    // on a pool thread: a hide waits for the window's own thread, and that of a helper window (Firefox: 137 ms) must
    // not hold up the events of the real one
    string name = kind == WindowEvents.Create ? "CREATE" : "SHOW";
    Interlocked.Increment(ref hiding);
    ThreadPool.QueueUserWorkItem(_ => {
      try { HideNew(window, found, name, visible); }
      finally { Interlocked.Decrement(ref hiding); }
    });
    if (Loaded(Win32.Title(window))) done = true;
  }

  // The calls of Hide return only after the app's thread took their messages, so a second thread looks when the
  // window was really gone from the screen.
  void HideNew(IntPtr window, HiddenWindow found, string name, bool visible) {
    const int LongestLook = 3000;
    long seenGone = -1;
    var looked = new ManualResetEvent(false);
    ThreadPool.QueueUserWorkItem(_ => {
      for (int i = 0; i < LongestLook && seenGone < 0; i++) {
        if (Win32.Invisible(window)) Interlocked.Exchange(ref seenGone, SinceLaunch(Win32.GetTickCount()));
        else Thread.Sleep(1);
      }
      looked.Set();
    });
    string steps = Win32.Hide(window);
    long hidden = SinceLaunch(Win32.GetTickCount());
    looked.WaitOne(LongestLook + 100);
    long gone = Interlocked.Read(ref seenGone);
    found.Gone = gone >= 0 && gone < hidden ? gone : hidden;
    Say("event " + name + " " + window.ToInt64() + " create-ms " + found.Created + " off-ms " + gone +
      " cloak-ms " + hidden +
      (found.Shown < 0 ? "" : " show-ms " + found.Shown) + " sw-ms " + clock.ElapsedMilliseconds + " vis " + visible +
      " [" + steps + "]");
  }

  // compiles every method and loads every native call now, not inside the first event
  void WarmUp() {
    const BindingFlags All = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance |
      BindingFlags.Static | BindingFlags.DeclaredOnly;
    foreach (Type type in new[] { typeof(Win32), typeof(WindowEvents), typeof(AppFamily), typeof(Hider) })
      foreach (MethodInfo method in type.GetMethods(All)) RuntimeHelpers.PrepareMethod(method.MethodHandle);
    Win32.GetAncestor(InFront, 2);
    Win32.Hidden(InFront);
    Win32.Hide(IntPtr.Zero);
    family.Has(Win32.ProcessOf(InFront));
    Loaded(Win32.Title(InFront));
    ThreadPool.SetMinThreads(8, 8);
    for (int i = 0; i < 4; i++) ThreadPool.QueueUserWorkItem(_ => Win32.OffScreen(IntPtr.Zero));
  }

  // on its own thread: ShellExecute can take hundreds of ms, and this thread must be free for every event
  void Launch(string program, string arguments) {
    new Thread(() => {
      var start = new ProcessStartInfo(program, arguments);
      start.UseShellExecute = true;
      try {
        using (Process process = Process.Start(start)) family.Launched((uint)process.Id);
      } catch (Exception error) { // whatever it is, it is the answer of this launch
        LaunchError = error.Message;
        done = true;
      }
    }).Start();
  }

  public Outcome Run(string program, string arguments, int timeout) {
    Win32.timeBeginPeriod(1);
    Thread.CurrentThread.Priority = ThreadPriority.Highest;
    InFront = Win32.GetForegroundWindow();
    WarmUp();
    var events = new WindowEvents(OnEvent);
    // one narrow hook each: a hook for the whole range queued every focus and value event of every app before a
    // CREATE (26 ms)
    uint[] kinds = { WindowEvents.Foreground, WindowEvents.Create, WindowEvents.Show, WindowEvents.LocationChange,
      WindowEvents.NameChange };
    if (!Array.TrueForAll(kinds, kind => events.Hook(kind, kind, WindowEvents.AnyProcess))) {
      events.Unhook();
      return Outcome.NoHook;
    }
    launchTick = Win32.GetTickCount();
    clock.Restart();
    Launch(program, arguments);
    events.Pump(100, () => !done && clock.ElapsedMilliseconds < timeout);
    events.Unhook();
    for (int i = 0; i < 200 && hiding > 0; i++) Thread.Sleep(10);
    if (LaunchError != null) return Outcome.NoLaunch;
    return done ? Outcome.Loaded : Outcome.TimedOut;
  }
}

// Keeps one hidden window hidden, off the taskbar and without the focus for some seconds more. The app's late setup
// comes after its title loaded and the launcher ended: Terminal adds its taskbar button about 1.7 s in and takes the
// focus, so that the user's typing would land in a window they cannot see; Firefox moves its window back about 1 s
// in.
public class StayHidden {
  public readonly List<string> Log = new List<string>();
  public int HiddenAgain, TabsDeleted, GivenBack;
  readonly IntPtr window, inFront;
  readonly Stopwatch clock = Stopwatch.StartNew();

  public StayHidden(IntPtr window, IntPtr inFront) {
    this.window = window;
    this.inFront = inFront;
  }

  bool StillHidden() {
    return Win32.IsWindow(window) && Win32.GetPropW(window, Win32.ShownMark) == IntPtr.Zero;
  }

  void GiveBack(string why) {
    if (inFront == IntPtr.Zero || inFront == window || !Win32.IsWindow(inFront)) return;
    if (Win32.GetForegroundWindow() != window) return;
    Win32.SetForegroundWindow(inFront);
    if (Win32.GetForegroundWindow() == window) Win32.ForegroundWithInputOf(window, inFront);
    GivenBack++;
    Log.Add("foreground given back to " + inFront.ToInt64() + " (" + why + ") at " + clock.ElapsedMilliseconds +
      (Win32.GetForegroundWindow() == window ? ": still with the hidden window" : ""));
  }

  void OnEvent(IntPtr hook, uint kind, IntPtr changed, int item, int child, uint thread, uint time) {
    if (!StillHidden()) return;
    if (kind == WindowEvents.Foreground) {
      if (changed == window) GiveBack("foreground event");
    } else if (Win32.ProcessOf(changed) == Win32.ProcessOf(window)) {
      if (changed != window && item != 0 || Win32.HasNoTaskbarButton(window) && Win32.Invisible(window)) return;
      Win32.Hide(window);
      HiddenAgain++;
      Log.Add("rehid on " + kind.ToString("X") + " " + changed.ToInt64() + " at " + clock.ElapsedMilliseconds);
    } else if (kind <= WindowEvents.Reorder) { // the shell's windows changed: a taskbar button may have come
      Win32.DeleteTab(window);
      TabsDeleted++;
    }
  }

  public void Run(int milliseconds) {
    GiveBack("at start");
    uint shell = Win32.ProcessOf(Win32.FindWindowW("Shell_TrayWnd", null)), app = Win32.ProcessOf(window);
    var events = new WindowEvents(OnEvent);
    if (!events.Hook(WindowEvents.Create, WindowEvents.Reorder, shell)) Log.Add("no events from the taskbar");
    if (!events.Hook(WindowEvents.Create, WindowEvents.NameChange, app)) Log.Add("no events from the app");
    if (!events.Hook(WindowEvents.Foreground, WindowEvents.Foreground, app)) Log.Add("no focus events from the app");
    clock.Restart();
    events.Pump(250, () => clock.ElapsedMilliseconds < milliseconds && StillHidden());
    events.Unhook();
  }
}
