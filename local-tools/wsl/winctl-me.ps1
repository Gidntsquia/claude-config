# me: the Windows Terminal window this session runs in, found by a marker in its title or its text.

function Find-TerminalsByText([string]$marker) {
  Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
  $mostText = 400000
  $className = [System.Windows.Automation.AutomationElement]::ClassNameProperty
  $isTerminal = New-Object System.Windows.Automation.PropertyCondition($className, 'CASCADIA_HOSTING_WINDOW_CLASS')
  $isPane = New-Object System.Windows.Automation.PropertyCondition($className, 'TermControl')
  $children = [System.Windows.Automation.TreeScope]::Children
  $descendants = [System.Windows.Automation.TreeScope]::Descendants
  $textPattern = [System.Windows.Automation.TextPattern]::Pattern
  foreach ($terminal in [System.Windows.Automation.AutomationElement]::RootElement.FindAll($children, $isTerminal)) {
    foreach ($pane in $terminal.FindAll($descendants, $isPane)) {
      try {
        $text = $pane.GetCurrentPattern($textPattern).DocumentRange.GetText($mostText)
      } catch { # a pane that closed meanwhile: the others can still hold the marker
        [Console]::Error.WriteLine("winctl: a terminal pane was not read: $($_.Exception.Message)")
        continue
      }
      if ($text.Contains($marker)) {
        [IntPtr]$terminal.Current.NativeWindowHandle
        break
      }
    }
  }
}

# One tmux session attached in several terminals shows its marker in each: the one in front counts, else the topmost.
function Write-Terminal($found, [string]$note) {
  $front = [Win32]::GetForegroundWindow()
  $window = if ($found -contains $front) { $front } else { $found[0] }
  Say "me: $(Format-Place $window)$note"
  if ($found.Count -gt 1) { Say "me: took $([int64]$window) of $($found.Count)" }
}

function Find-Terminal([string]$marker) {
  $found = @(Find-Windows $marker)
  if ($found.Count) { return Write-Terminal $found '' }
  # a tab renamed by hand ignores the title a program sets, so win.sh also shows the marker in tmux's status line
  $byText = @(Find-TerminalsByText $marker)
  $inOrder = @([Win32]::All() | Where-Object { $byText -contains $_ })
  if ($inOrder.Count) { return Write-Terminal $inOrder ' (text marker)' }
  $terminals = [Win32]::All() | Where-Object { [Win32]::Title($_) -match 'Terminal|Ubuntu|WSL|bash|claude|tmux' }
  Stop-With "not found: 0 windows hold '$marker'; terminal candidates: $(Format-Holders $terminals)"
}
