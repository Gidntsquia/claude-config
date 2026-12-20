# Sets Windows Terminal to a fixed volume in the Windows volume mixer, once per logon.
# Windows resets it to 100% after reboots. The mixer entry only exists after Terminal first plays a sound,
# so this waits (idle, event-driven) for that, sets $Level, and exits.
param([int]$Level = 18, [string]$Process = 'WindowsTerminal')
Add-Type -TypeDefinition @"
using System;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Threading;

// The slots of these COM interfaces are found by position: a method that is not used only holds its place.
[Guid("BCDE0395-E52F-467C-8E3D-C4579291692E"), ComImport] class MMDeviceEnumerator {}
[Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IMMDeviceEnumerator {
  int NotImpl1();
  int GetDefaultAudioEndpoint(int dataFlow, int role, out IMMDevice ep);
}
[Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IMMDevice {
  int Activate(ref Guid iid, int ctx, IntPtr p, [MarshalAs(UnmanagedType.IUnknown)] out object o);
}
[Guid("77AA99A0-1BD6-484F-8BC7-2C654C9A9B6F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IAudioSessionManager2 {
  int a(); int b();
  int GetSessionEnumerator(out IAudioSessionEnumerator e);
  int RegisterSessionNotification(IAudioSessionNotification n);
  int UnregisterSessionNotification(IAudioSessionNotification n);
}
[Guid("641DD20B-4D41-49CC-ABA3-174B9477BB08"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown), ComVisible(true)]
public interface IAudioSessionNotification {
  [PreserveSig] int OnSessionCreated([MarshalAs(UnmanagedType.IUnknown)] object s);
}
[Guid("E2F5BB11-0570-40CA-ACDD-3AA01277DEE8"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IAudioSessionEnumerator {
  int GetCount(out int c);
  int GetSession(int i, out IAudioSessionControl2 s);
}
[Guid("bfb7ff88-7239-4fc9-8fa2-07c950be9c6d"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IAudioSessionControl2 {
  int a(); int b(); int c(); int d(); int e(); int f(); int g(); int h(); int i(); int j(); int k();
  int GetProcessId(out uint pid);
}
[Guid("87CE5498-68D6-44E5-9215-6DA47EF883D8"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface ISimpleAudioVolume {
  int SetMasterVolume(float l, ref Guid g);
}
[ComVisible(true)] public class TerminalVolume : IAudioSessionNotification {
  const int Playback = 0, Multimedia = 1, EveryContext = 23;
  readonly string process;
  readonly float level;
  readonly ManualResetEvent done = new ManualResetEvent(false);

  TerminalVolume(string process, float level) {
    this.process = process;
    this.level = level;
  }

  static string ProcessName(uint id) {
    try { return Process.GetProcessById((int)id).ProcessName; }
    catch (ArgumentException) { return null; } // it has ended
    catch (InvalidOperationException) { return null; } // it ended just now
  }

  void SetIfTerminal(object audioSession) {
    uint id;
    ((IAudioSessionControl2)audioSession).GetProcessId(out id);
    if (ProcessName(id) != process) return;
    var noContext = Guid.Empty;
    ((ISimpleAudioVolume)audioSession).SetMasterVolume(level, ref noContext);
    done.Set();
  }

  public int OnSessionCreated(object audioSession) {
    SetIfTerminal(audioSession);
    return 0;
  }

  static IAudioSessionManager2 SessionManager() {
    IMMDevice speakers;
    ((IMMDeviceEnumerator)new MMDeviceEnumerator()).GetDefaultAudioEndpoint(Playback, Multimedia, out speakers);
    var wanted = typeof(IAudioSessionManager2).GUID;
    object manager;
    speakers.Activate(ref wanted, EveryContext, IntPtr.Zero, out manager);
    return (IAudioSessionManager2)manager;
  }

  public static void Run(string process, float level) {
    var volume = new TerminalVolume(process, level);
    var manager = SessionManager();
    manager.RegisterSessionNotification(volume);
    IAudioSessionEnumerator sessions;
    manager.GetSessionEnumerator(out sessions);
    int count;
    sessions.GetCount(out count);
    for (int i = 0; i < count; i++) {
      IAudioSessionControl2 audioSession;
      sessions.GetSession(i, out audioSession);
      volume.SetIfTerminal(audioSession);
    }
    volume.done.WaitOne();
    manager.UnregisterSessionNotification(volume);
  }
}
"@
[TerminalVolume]::Run($Process, $Level / 100.0)
