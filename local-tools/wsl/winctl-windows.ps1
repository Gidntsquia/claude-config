# The desktop's windows and this session's: find one, say where it is, move it, keep it on top, close it.

$Behind = $env:EVSHOW_BEHIND -eq '1' # tests: windows go to the bottom of the z-order, never on top or to the front

# ---- this session's windows ------------------------------------------------------------------------------------------
# One line `HWND|title it was opened under` per window this session opened, oldest first (win.sh names the file).

$RegistryFile = if ($env:EVSHOW_LAUNCHED) { $env:EVSHOW_LAUNCHED } else { Join-Path $PSScriptRoot 'launched.txt' }
$Registry = New-Object System.Collections.Generic.List[object]

function Add-Entry($window, [string]$opened) {
  $Registry.Add([pscustomobject]@{ Window = [IntPtr]$window; Opened = $opened })
  [void][Win32]::Registered.Add($window)
}

function Read-Registry {
  if (-not (Test-Path $RegistryFile)) { return }
  foreach ($line in Get-Content $RegistryFile) {
    $number, $opened = $line.Split('|', 2)
    $window = 0L
    if ([int64]::TryParse($number, [ref]$window)) { Add-Entry ([IntPtr]$window) $opened }
  }
}

function Register-Window($window, [string]$opened) {
  if ([Win32]::Registered.Contains($window)) { return }
  Add-Content -Path $RegistryFile -Value "$([int64]$window)|$opened"
  Add-Entry $window $opened
}

# ---- one window ------------------------------------------------------------------------------------------------------

function Get-Window([string]$text) {
  $number = 0L
  if (-not [int64]::TryParse($text, [ref]$number) -or $number -le 1) {
    Stop-With "error: '$text' is not an HWND (title lookup is only in find/show)"
  }
  if (-not [Win32]::IsWindow([IntPtr]$number)) { Stop-With "error: window $text no longer exists" }
  [IntPtr]$number
}

function Get-OwnWindow([string]$text) {
  $window = Get-Window $text
  $title = [Win32]::Title($window)
  $own = $Registry | Where-Object { $_.Window -eq $window -and (Test-Holds $title $_.Opened) }
  if (-not $own) {
    Stop-With ("error: window $text was not launched by this evaluator " +
      '(not registered by show/term-open, or its title changed); refusing')
  }
  $window
}

function Test-Holds([string]$text, [string]$part) {
  $text.IndexOf($part, [StringComparison]::OrdinalIgnoreCase) -ge 0
}

function Find-Windows([string]$title) { [Win32]::All() | Where-Object { Test-Holds ([Win32]::Title($_)) $title } }

# a title that is only the app's own name or its start page: nothing was loaded into the window
function Test-Blank([string]$title) {
  $page = ($title -replace '\s+[-\u2014\u2013]\s+(Mozilla Firefox)( Private Browsing)?\s*$', '').Trim()
  '', 'Mozilla Firefox', 'Firefox', 'New Tab', 'Windows Terminal' -contains $page
}

function Format-Holders($windows) { # HWND|cloaked|title
  ($windows | ForEach-Object { "$([int64]$_)|$([int][Win32]::Hidden($_))|$([Win32]::Title($_))" }) -join '; '
}

function Format-Place($window) { # HWND L T W H MAX
  "$([int64]$window) $([Win32]::RectOf($window)) $([int][Win32]::IsZoomed($window))"
}

function ConvertTo-Place($four) { [Win32+Rect]::At([int]$four[0], [int]$four[1], [int]$four[2], [int]$four[3]) }

function Close-Window($window) {
  [void][Win32]::PostMessage($window, [Win32]::CloseMessage, [IntPtr]::Zero, [IntPtr]::Zero)
}

function Restore-Window($window) {
  $showNormal = 1
  foreach ($command in [Win32]::ShowNoActivate, [Win32]::Restore, $showNormal) {
    if (-not [Win32]::IsIconic($window) -and -not [Win32]::IsZoomed($window)) { return }
    [void][Win32]::ShowWindow($window, $command)
    if ($Behind) { Move-ToBottom $window }
    for ($i = 0; $i -lt 8 -and [Win32]::IsIconic($window); $i++) { Start-Sleep -Milliseconds 125 }
  }
}

# ---- z-order ---------------------------------------------------------------------------------------------------------

$TopmostLog = Join-Path $env:TEMP 'evshow-topmost.log'
$TopmostNote = '' # what show says when a window did not take the flag at once

function Clear-Topmost($window) {
  [void][Win32]::SetOrder($window, [Win32]::ToNotTopmost, [Win32]::MakeVisible)
}

function Move-ToBottom($window) {
  Clear-Topmost $window
  foreach ($i in 1..3) {
    [void][Win32]::SetOrder($window, [Win32]::ToBottom, 0)
    Start-Sleep -Milliseconds 120
  }
}

function Move-ToFront($window) { if ($Behind) { Move-ToBottom $window } else { Set-Topmost $window } }

# On a fresh window the flag sometimes does not set although SetWindowPos returns true (about 1 open in 20, only
# Firefox so far; on a settled window 150 of 150 set). The cause is not known, so the remedies run in order until it
# is set.
function Set-Topmost($window) {
  [void][Win32]::SetOrder($window, [Win32]::ToTopmost, [Win32]::MakeVisible)
  if ([Win32]::IsTopmost($window) -or -not [Win32]::IsWindow($window)) { return }
  $how = Repair-Topmost $window
  $result = if ($how) { "set by $how" } else {
    'still not topmost after 5 plain calls, SWP_NOSENDCHANGING and attached input'
  }
  $script:TopmostNote = "show-note: window $([int64]$window) '$([Win32]::Title($window))' " +
    "did not take topmost at first: $result"
  if (-not $how) { Write-TopmostRefusal $window }
}

function Repair-Topmost($window) { # the remedy that worked, or nothing
  foreach ($i in 1..5) {
    Start-Sleep -Milliseconds 100
    [void][Win32]::SetOrder($window, [Win32]::ToTopmost, [Win32]::MakeVisible)
    if ([Win32]::IsTopmost($window)) { return "plain call again x$i" }
  }
  [void][Win32]::SetOrder($window, [Win32]::ToTopmost, [Win32]::MakeVisible -bor [Win32]::NoSendChanging)
  if ([Win32]::IsTopmost($window)) { return 'SWP_NOSENDCHANGING' }
  [Win32]::TopmostWithItsInput($window)
  if ([Win32]::IsTopmost($window)) { return 'input attached to its thread' }
}

function Write-TopmostRefusal($window) {
  $report = [Win32]::TopmostReport($window)
  if ([Win32]::IsTopmost($window)) { return } # the report's own call set it
  $others = [Win32]::All() | Where-Object { [Win32]::IsTopmost($_) } |
    ForEach-Object { "$([int64]$_) '$([Win32]::Title($_))'" }
  $line = "$((Get-Date).ToString('yyyy-MM-dd HH:mm:ss.fff')) local  window $([int64]$window) " +
    "'$([Win32]::Title($window))' refused topmost: $report; topmost now: $($others -join ', ')"
  Add-Content -Path $TopmostLog -Value $line -ErrorAction Continue # a full disk must not stop the show
}
