# hidden, linger, close-cloaked and zlog: windows that are open without the user seeing them (Hider.cs does the hiding).

function New-AppFamily([string]$app, [string]$program) {
  if ($app -eq 'firefox') {
    $folder = (Split-Path $program -Parent).TrimEnd('\') + '\'
    return [AppFamily]::new($folder.ToLowerInvariant(), @())
  }
  [AppFamily]::new('', @('WindowsTerminal', 'wt', 'OpenConsole'))
}

function Open-Hidden([string]$app, [string]$program, [string]$arguments, [string]$title, [double]$seconds) {
  # with Shift down (the user is typing) Firefox asks "Open Firefox in Troubleshoot Mode?" instead of opening the page
  if ($app -eq 'firefox') { $env:MOZ_DISABLE_SAFE_MODE_KEY = '1' }
  $hider = [Hider]::new((New-AppFamily $app $program), $title)
  $outcome = $hider.Run($program, $arguments, [int]($seconds * 1000))
  if ($outcome -eq 'TimedOut' -and $app -eq 'firefox') { Stop-AtFirefoxPrompt $hider }
  if ($hider.Dialogs.Count) { Stop-AtDialog $hider $app $title }
  foreach ($entry in $hider.Windows.GetEnumerator()) {
    $window = $entry.Key
    $now = [Win32]::Title($window)
    if (-not [Win32]::IsWindow($window) -or -not (Test-Holds $now $title)) { continue }
    Register-Window $window $title
    Say "hidden: $([int64]$window) $($entry.Value.Exposure) $now (create $($entry.Value.Times))"
  }
  Say "hide-log: fg0 $([int64]$hider.InFront)"
  Write-HideLog $hider
  if ($hider.GivenBack) { Say "hide-log: foreground given back $($hider.GivenBack)x" }
  if ($hider.MovedBack) { Say "hide-log: moved back off-screen $($hider.MovedBack)x" }
  if ($outcome -eq 'Loaded') { return }
  Register-Leftovers $hider $title
  Stop-With "not hidden: $(Get-WhyNotHidden $hider $outcome $title $seconds)"
}

function Write-HideLog($hider) { foreach ($line in $hider.Log) { Say "hide-log: $line" } }

# what was hidden without loading its title: close-cloaked finds it in the registry
function Register-Leftovers($hider, [string]$title) {
  foreach ($window in $hider.Windows.Keys) {
    if ([Win32]::IsWindow($window) -and [Win32]::RectOf($window).Width -gt 300) { Register-Window $window $title }
  }
}

function Get-WhyNotHidden($hider, $outcome, [string]$title, [double]$seconds) {
  if ($outcome -eq 'NoHook') { return 'SetWinEventHook failed' }
  if ($outcome -eq 'NoLaunch') { return "launch failed: $($hider.LaunchError)" }
  $titles = $hider.Windows.Keys | ForEach-Object { [Win32]::Title($_) } | Where-Object { $_ } |
    ForEach-Object { "'$_'" }
  $seen = if ($titles) { ": $($titles -join ', ')" }
  "title not loaded within ${seconds}s (want '$title'; hidden $($hider.Windows.Count) window(s)$seen)"
}

# Firefox's own prompts are no Windows dialogs. "Close Firefox" means that a stuck instance holds the profile. The
# process this run started would hold it next and block every later launch, so it is ended.
function Stop-AtFirefoxPrompt($hider) {
  $asked = 'Open Firefox in Troubleshoot Mode?', 'Close Firefox'
  $prompts = @($hider.Windows.Keys | Where-Object { $asked -contains [Win32]::Title($_) })
  if (-not $prompts.Count) { return }
  $title = [Win32]::Title($prompts[0])
  Write-HideLog $hider
  foreach ($prompt in $prompts) { Stop-Process -Id ([Win32]::ProcessOf($prompt)) -Force -ErrorAction Continue }
  Stop-With "not hidden: Firefox dialog: $title (its process was ended)"
}

# the app answered the launch with a dialog, hidden like any window of it: say what it asks and close it
function Stop-AtDialog($hider, [string]$app, [string]$title) {
  $asks = [Win32]::Title($hider.Dialogs[0])
  foreach ($dialog in $hider.Dialogs) {
    $text = Read-Dialog $dialog
    if ($text) { $asks = $text }
    Close-Window $dialog
  }
  Write-HideLog $hider
  Register-Leftovers $hider $title
  $name = if ($app -eq 'firefox') { 'Firefox' } else { $app }
  Stop-With "not hidden: $name dialog: $asks"
}

function Read-Dialog($dialog) { # the text in it, which the app may still be filling in
  Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
  $isText = New-Object System.Windows.Automation.PropertyCondition(
    [System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Text)
  $failure = ''
  for ($i = 0; $i -lt 10 -and [Win32]::IsWindow($dialog); $i++) {
    Start-Sleep -Milliseconds 200
    try {
      $element = [System.Windows.Automation.AutomationElement]::FromHandle($dialog)
      $parts = $element.FindAll([System.Windows.Automation.TreeScope]::Descendants, $isText)
      $text = ($parts | ForEach-Object { $_.Current.Name }) -join ' '
      if ($text.Trim()) { return ($text -replace '\s+', ' ').Trim() }
    } catch { # the dialog is still being built, or it closed: its title is reported instead
      $failure = $_.Exception.Message
    }
  }
  if ($failure) { Say "hide-log: dialog text not read: $failure" }
}

function Wait-Hidden($window, [int]$milliseconds, $inFront) {
  $keeper = [StayHidden]::new($window, $inFront)
  $keeper.Run($milliseconds)
  Say "linger done: rehid $($keeper.HiddenAgain) deltab $($keeper.TabsDeleted) fgback $($keeper.GivenBack)"
  foreach ($line in $keeper.Log) { Say "linger: $line" }
}

# close this session's windows that were never shown: all, or those opened under the title. One that shows another
# page now is someone else's: it is named and left alone.
function Close-Cloaked([string]$title) {
  foreach ($entry in $Registry) {
    $window = $entry.Window
    if (-not (Test-Holds $entry.Opened $title)) { continue }
    if (-not [Win32]::IsWindow($window) -or -not [Win32]::Hidden($window)) { continue }
    $now = [Win32]::Title($window)
    if (-not (Test-Holds $now $entry.Opened) -and -not (Test-Blank $now)) {
      Say "left cloaked: $([int64]$window) opened as '$($entry.Opened)' now shows '$now'"
      continue
    }
    Close-Window $window
    Say "closed cloaked: $([int64]$window) $now"
  }
}

# ten times a second: `t <ET time>`, then `HWND|topmost|cloaked|iconic|L T W H|title` per window, top to bottom
function Write-WindowLog([double]$seconds) {
  $eastern = [TimeZoneInfo]::FindSystemTimeZoneById('Eastern Standard Time')
  $end = (Get-Date).AddSeconds($seconds)
  [void][Win32]::timeBeginPeriod(1) # a sleep then ends within about 1 ms
  $clock = [Diagnostics.Stopwatch]::StartNew()
  for ($round = 1; (Get-Date) -lt $end; $round++) {
    $block = New-Object System.Text.StringBuilder
    $now = [TimeZoneInfo]::ConvertTime((Get-Date), $eastern)
    [void]$block.Append("t $($now.ToString('HH:mm:ss.fff'))`n")
    foreach ($window in [Win32]::All()) {
      $flags = [Win32]::IsTopmost($window), [Win32]::Hidden($window), [Win32]::IsIconic($window) |
        ForEach-Object { [int]$_ }
      $line = @([int64]$window) + $flags + [Win32]::RectOf($window) + [Win32]::Title($window) -join '|'
      [void]$block.Append("$line`n")
    }
    [Console]::Out.Write($block.ToString())
    $rest = $round * 100 - $clock.ElapsedMilliseconds # from the start, so that the cost of a round does not add up
    if ($rest -gt 0) { Start-Sleep -Milliseconds $rest }
  }
}
