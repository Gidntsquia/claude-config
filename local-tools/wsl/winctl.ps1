# The windows of the Windows desktop, for win.sh and win-app.sh. One argument: the action and its arguments, 0x1F
# between them (a negative number must not be a separate -File argument). The callers pass it in $env:WINCTL_LINE
# (through WSLENV), because WSL refuses some argument strings with "Invalid argument".
param([string]$Line)
$ErrorActionPreference = 'Stop'
if ($env:WINCTL_LINE) { $Line = $env:WINCTL_LINE }
$Words = $Line.Split([char]0x1F)
$Action = $Words[0]
$Given = @($Words | Select-Object -Skip 1)

trap {
  $verb = switch -Regex ($Action) {
    '^(show|start|next)$' { 'shown' }
    '^(find|me)$' { 'found' }
    '^(close|close-cloaked)$' { 'closed' }
    '^(place|setwin)$' { 'placed' }
    default { $Action }
  }
  Say "not ${verb}: error: $(($_.Exception.Message -replace '\s+', ' ').Trim())"
  exit 1
}

# straight to the console: a function that prints can return a value too
function Say([string]$text) { [Console]::Out.WriteLine($text) }

function Stop-With([string]$text) {
  Say $text
  exit 1
}

function Get-Given([int]$index, $default) {
  if ($Given.Count -gt $index -and $Given[$index]) { $Given[$index] } else { $default }
}

function Get-GivenPlace([int]$first) { # X Y W H from that argument on, or nothing
  if (Get-Given ($first + 3)) { ConvertTo-Place $Given[$first..($first + 3)] }
}

$Sources = if ('hidden', 'linger' -contains $Action) { 'Win32.cs', 'Hider.cs' } else { , 'Win32.cs' }
Add-Type -Path ($Sources | ForEach-Object { Join-Path $PSScriptRoot $_ })
. "$PSScriptRoot\winctl-windows.ps1"
. "$PSScriptRoot\winctl-show.ps1"
. "$PSScriptRoot\winctl-hide.ps1"
. "$PSScriptRoot\winctl-me.ps1"
[void][Win32]::SetProcessDPIAware()
Read-Registry

switch ($Action) {
  'fginfo' { Say (Format-Place ([Win32]::GetForegroundWindow())) }
  'wininfo' { Say (Format-Place (Get-Window $Given[0])) }
  'list-topmost' {
    foreach ($window in [Win32]::All()) {
      if ([Win32]::IsTopmost($window)) { Say "$([int64]$window) $([Win32]::Title($window))" }
    }
  }
  'find' {
    $found = @(Find-Windows $Given[0])
    if ($found.Count -eq 1) {
      Say "$([int64]$found[0]) $([Win32]::Title($found[0]))"
    } else {
      $holders = if ($found.Count) { ": $(Format-Holders $found)" }
      Stop-With "not found: $($found.Count) windows hold '$($Given[0])'$holders"
    }
  }
  'me' { Find-Terminal $Given[0] }
  'reg' {
    Register-Window (Get-Window $Given[0]) $Given[1]
    Say "registered $($Given[0])"
  }
  'setwin' { # HWND X Y W H maximized
    $window = Get-Window $Given[0]
    foreach ($command in [Win32]::ShowNoActivate, [Win32]::Restore) {
      if ([Win32]::IsIconic($window) -or [Win32]::IsZoomed($window)) { [void][Win32]::ShowWindow($window, $command) }
    }
    [Win32]::MoveTo($window, (Get-GivenPlace 1))
    if ($Given[5] -eq '1') { [void][Win32]::ShowWindow($window, [Win32]::Maximize) }
    Say "now $([Win32]::RectOf($window)) $([int][Win32]::IsZoomed($window))"
  }
  'place' {
    $window = Get-OwnWindow $Given[0]
    Restore-Window $window
    [Win32]::MoveTo($window, (Get-GivenPlace 1))
    Say "placed: $([Win32]::Title($window)) $([Win32]::RectOf($window))"
  }
  'front' {
    $window = Get-OwnWindow $Given[0]
    Restore-Window $window
    Move-ToFront $window
    if ([Win32]::IsIconic($window)) { Stop-With "error: window $($Given[0]) still minimized" }
    Say "front: $([Win32]::Title($window)) $([Win32]::RectOf($window))"
  }
  'untop' {
    $window = Get-Window $Given[0]
    Clear-Topmost $window
    Say "untop: $([Win32]::Title($window))"
  }
  'close' {
    $window = Get-OwnWindow $Given[0]
    $title = [Win32]::Title($window)
    Close-Window $window
    Say "closed: $title"
  }
  'show' { # title X Y W H [seconds [terminal's HWND [X Y W H of the terminal, if it is in the way]]]
    $terminal = if (Get-Given 6) { Get-Window $Given[6] }
    Show-Item $Given[0] (Get-GivenPlace 1) (Get-Given 5 15) $terminal (Get-GivenPlace 7)
  }
  'start' { # title X Y W H seconds, X Y W H of the terminal [terminal's HWND, else the window in front [PNG to save]]
    $terminal = if (Get-Given 10) { Get-Window $Given[10] } else { [Win32]::GetForegroundWindow() }
    Say "fginfo $(Format-Place $terminal)"
    Move-Terminal $terminal (Get-GivenPlace 6)
    Say "placed foreground $([Win32]::RectOf($terminal))"
    Show-Item $Given[0] (Get-GivenPlace 1) $Given[5] $terminal $null (Get-Given 11)
  }
  'next' { # HWND to close or 0, title X Y W H seconds [terminal's HWND [PNG to save [X Y W H of the terminal]]]
    $terminal = if (Get-Given 7) { Get-Window $Given[7] }
    Close-Previous $Given[0]
    Show-Item $Given[1] (Get-GivenPlace 2) $Given[6] $terminal (Get-GivenPlace 9) (Get-Given 8)
  }
  'hidden' { Open-Hidden $Given[0] $Given[1] $Given[2] $Given[3] $Given[4] }
  'linger' { # HWND, milliseconds, HWND that was in front before the launch
    Wait-Hidden (Get-Window $Given[0]) $Given[1] ([IntPtr][int64]$Given[2])
  }
  'close-cloaked' { Close-Cloaked (Get-Given 0 '') }
  'zlog' { Write-WindowLog $Given[0] }
  default { Stop-With "error: unknown action '$Action'" }
}
