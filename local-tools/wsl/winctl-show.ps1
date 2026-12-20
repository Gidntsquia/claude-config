# show, start and next: one window, found by its title, at a place on the screen where the user sees it.

function Wait-Windows([string]$title, [double]$seconds) {
  $end = (Get-Date).AddSeconds($seconds)
  while ($true) {
    $found = @(Find-Windows $title)
    if ($found.Count -or (Get-Date) -gt $end) { return $found }
    Start-Sleep -Milliseconds 200
  }
}

function Stop-NotFound([string]$title, [double]$seconds) {
  # a link the user clicked lands in the newest Firefox window, which then has another title than it was opened under
  $taken = $Registry | Where-Object { (Test-Holds $_.Opened $title) -and [Win32]::IsWindow($_.Window) } |
    Select-Object -First 1
  if ($taken) {
    Stop-With ("not shown: window $([int64]$taken.Window) opened as '$($taken.Opened)' " +
      "now shows '$([Win32]::Title($taken.Window))' (another page was opened in it)")
  }
  Stop-With "not shown: no window matches '$title' after ${seconds}s"
}

# of several windows under one title: the newest this session opened that has a page; its other hidden ones are closed
function Select-Newest($found, [string]$title) {
  $own = @($Registry | Where-Object { $found -contains $_.Window } | ForEach-Object { $_.Window })
  if (-not $own.Count) {
    Stop-With ("not shown: $($found.Count) windows match '$title', none opened by this session: " +
      (Format-Holders $found))
  }
  $loaded = @($own | Where-Object { -not (Test-Blank ([Win32]::Title($_))) })
  $newest = if ($loaded.Count) { $loaded[-1] } else { $own[-1] }
  foreach ($other in $own) {
    if ($other -eq $newest -or -not [Win32]::Hidden($other)) { continue }
    Say "closed duplicate: $([int64]$other)|1|$([Win32]::Title($other))"
    Close-Window $other
  }
  $newest
}

function Select-Item([string]$title, [double]$seconds) {
  $found = @(Wait-Windows $title $seconds)
  if (-not $found.Count) { Stop-NotFound $title $seconds }
  $window = if ($found.Count -gt 1) { Select-Newest $found $title } else { $found[0] }
  if (Test-Blank ([Win32]::Title($window))) { Stop-With "not shown: blank window $([int64]$window)" }
  $window
}

# A terminal over the item's place (a maximized one, after a first show that failed) is moved away before the item
# shows. One that cannot be moved leaves the item hidden.
function Clear-Place($window, $place, $terminal, $terminalPlace) {
  if (-not $place.Meets([Win32]::RectOf($terminal))) { return }
  if ($terminalPlace) {
    Move-Terminal $terminal $terminalPlace
    Start-Sleep -Milliseconds 150
    Say "placed terminal $([int64]$terminal) $([Win32]::RectOf($terminal))"
  }
  $now = [Win32]::RectOf($terminal)
  if ($place.Meets($now)) {
    Stop-With ("not shown: window $([int64]$window) would overlap terminal $([int64]$terminal) ($now); " +
      'it stays hidden')
  }
}

function Move-Terminal($terminal, $place) {
  Restore-Window $terminal
  [Win32]::MoveTo($terminal, $place)
  if ($Behind) { Move-ToBottom $terminal }
}

# placed and ordered while it is still transparent, so that its first frame is in place
function Show-HiddenWindow($window, $place) {
  if (-not [Win32]::IsWindowVisible($window)) { [void][Win32]::ShowWindow($window, [Win32]::ShowNoActivate) }
  [Win32]::MoveTo($window, $place)
  Move-ToFront $window
  Start-Sleep -Milliseconds 100
  [Win32]::MoveTo($window, $place)
  [Win32]::Unhide($window)
}

# a fresh window, such as a new browser window, ignores the topmost flag until it has been minimized and restored
function Show-OpenWindow($window, $place) {
  if (-not [Win32]::IsIconic($window)) {
    [void][Win32]::ShowWindow($window, [Win32]::Minimize)
    Start-Sleep -Milliseconds 300
  }
  Restore-Window $window
  Start-Sleep -Milliseconds 300
  [Win32]::MoveTo($window, $place)
  Move-ToFront $window
}

function Get-Faults($window, $place, $terminal) {
  $edge = 16 # the invisible border Windows gives a window
  $rect = [Win32]::RectOf($window)
  $minimized = [Win32]::IsIconic($window)
  if ($minimized) { 'minimized' }
  if ([Win32]::Hidden($window)) { 'cloaked' }
  $left = [Win32]::GetSystemMetrics([Win32]::DesktopLeft) - $edge # below 0 with a monitor left of the first one
  $top = [Win32]::GetSystemMetrics([Win32]::DesktopTop) - $edge
  if ($minimized -or $rect.Left -lt $left -or $rect.Top -lt $top -or $rect.Width -le 100 -or $rect.Height -le 100) {
    'off screen'
  }
  if ($rect.Left -lt $place.Left - $edge) { "L=$($rect.Left) < $($place.Left)" }
  if (-not $Behind -and -not [Win32]::IsTopmost($window)) { 'not topmost' }
  if ($terminal -and $rect.Meets([Win32]::RectOf($terminal))) { 'overlaps terminal' }
}

# A window that refuses the topmost flag is still shown when it is the top window at its own place. A window the user
# raises later can cover it.
function Test-RaisedInstead($window) {
  [void][Win32]::SetOrder($window, [Win32]::ToTop, [Win32]::MakeVisible)
  Start-Sleep -Milliseconds 120
  if ([Win32]::Cover($window) -ne $window) { return $false }
  $script:TopmostNote = "show-note: window $([int64]$window) '$([Win32]::Title($window))' " +
    'would not take the always-on-top flag; shown raised instead: it is the top window at its place ' +
    '(details: %TEMP%\evshow-topmost.log)'
  $true
}

# why the user does not see the window; nothing when they do
function Get-WhyUnseen($window, $place, $terminal) {
  $faults = @(Get-Faults $window $place $terminal)
  $refusedFlag = $faults.Count -eq 1 -and $faults[0] -eq 'not topmost'
  if ($faults.Count -and -not ($refusedFlag -and (Test-RaisedInstead $window))) { return $faults }
  if ($Behind) { return }
  # the flags can all be right while another window still covers it
  $cover = [Win32]::Cover($window)
  if ($cover -ne $window) { "covered by $([int64]$cover) '$([Win32]::Title($cover))'" }
}

function Show-Item([string]$title, $place, [double]$seconds, $terminal, $terminalPlace, [string]$capture) {
  $window = Select-Item $title $seconds
  Register-Window $window $title
  $wasHidden = [Win32]::Hidden($window)
  if ($terminal) { Clear-Place $window $place $terminal $terminalPlace }
  $tries = @()
  foreach ($pause in 250, 750, 1500) {
    if ([Win32]::Hidden($window)) { Show-HiddenWindow $window $place } else { Show-OpenWindow $window $place }
    Start-Sleep -Milliseconds $pause
    $faults = @(Get-WhyUnseen $window $place $terminal)
    if (-not $faults.Count) {
      if ($capture) { Save-Screen $capture }
      if ($TopmostNote) { Say $TopmostNote }
      if ($tries.Count) { Say "show-tries: $($tries -join '; ')" }
      Say "shown: $([int64]$window) $([Win32]::Title($window)) $([Win32]::RectOf($window))"
      return
    }
    $tries += $faults -join ','
  }
  $at = [Win32]::RectOf($window)
  Clear-Topmost $window
  if ($wasHidden) { [void][Win32]::Hide($window) } else { [void][Win32]::ShowWindow($window, [Win32]::Minimize) }
  if ($TopmostNote) { Say $TopmostNote }
  Stop-With ("not shown: window $([int64]$window) $($faults -join ', ') ($at); tries: $($tries -join '; '); " +
    'hidden again')
}

function Close-Previous([string]$text) {
  if (-not $text -or $text -eq '0') { return }
  $number = 0L
  [void][int64]::TryParse($text, [ref]$number)
  if (-not [Win32]::IsWindow([IntPtr]$number)) { # not an error: the item before this one may have failed to show
    Say "old window $text already gone (never shown or closed): nothing to close"
    return
  }
  $window = Get-OwnWindow $text
  Clear-Topmost $window
  $title = [Win32]::Title($window)
  Close-Window $window
  Say "closed: $title"
}

function Save-Screen([string]$path) { # every monitor in one PNG
  Add-Type -AssemblyName System.Windows.Forms, System.Drawing
  $screen = [System.Windows.Forms.SystemInformation]::VirtualScreen
  $picture = New-Object System.Drawing.Bitmap $screen.Width, $screen.Height
  $canvas = [System.Drawing.Graphics]::FromImage($picture)
  try {
    $canvas.CopyFromScreen($screen.X, $screen.Y, 0, 0, $picture.Size)
    $picture.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
  } finally {
    $canvas.Dispose()
    $picture.Dispose()
  }
  Say "capture $path $($screen.Width)x$($screen.Height)"
}
