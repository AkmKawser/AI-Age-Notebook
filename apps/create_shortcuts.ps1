# Regenerate Windows taskbar-pinnable .lnk shortcuts inside apps/ pointing to the current repo location.
$repo = Split-Path -Parent $PSScriptRoot
$wsh = New-Object -ComObject WScript.Shell
$wscript = "$env:WINDIR\System32\wscript.exe"

$shortcuts = @(
  @{
    Name = "AI-Age Watcher Control.lnk"
    Vbs  = Join-Path $PSScriptRoot "watcher_gui\Watcher_Control.vbs"
    Ico  = Join-Path $PSScriptRoot "watcher_gui\watcher_app.ico"
    Dir  = Join-Path $PSScriptRoot "watcher_gui"
    Desc = "AI-Age-Notebook Watcher Mission Control (9 live daemons, Note + HTML Sync)"
  },
  @{
    Name = "AI-Age Architecture & Rules Hub.lnk"
    Vbs  = Join-Path $PSScriptRoot "docs_gui\Docs_Hub.vbs"
    Ico  = Join-Path $PSScriptRoot "docs_gui\docs_app.ico"
    Dir  = Join-Path $PSScriptRoot "docs_gui"
    Desc = "AI-Age-Notebook Architecture, Rules, Content Writing, Books & Courses Hub"
  }
)

foreach ($s in $shortcuts) {
  $lnkPath = Join-Path $PSScriptRoot $s.Name
  $sc = $wsh.CreateShortcut($lnkPath)
  $sc.TargetPath = $wscript
  $sc.Arguments = "`"$($s.Vbs)`""
  $sc.WorkingDirectory = $s.Dir
  $sc.IconLocation = "$($s.Ico),0"
  $sc.Description = $s.Desc
  $sc.Save()
  Write-Output "Created: $lnkPath -> $($s.Vbs)"
}
