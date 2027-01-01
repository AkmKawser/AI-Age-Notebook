# Regenerate Windows taskbar-pinnable .lnk shortcuts inside apps/ pointing straight to pythonw.exe (zero fragile VBS indirection).
$pyw = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $pyw) { $pyw = "C:\Users\USER\AppData\Local\Programs\Python\Python314\pythonw.exe" }
$wsh = New-Object -ComObject WScript.Shell

$shortcuts = @(
  @{
    Name = "AI-Age Watcher Control.lnk"
    Py   = Join-Path $PSScriptRoot "watcher_gui\watcher_control_gui.py"
    Ico  = Join-Path $PSScriptRoot "watcher_gui\watcher_app.ico"
    Dir  = Join-Path $PSScriptRoot "watcher_gui"
    Desc = "Multi-Agent-Notebook Watcher Mission Control (9 live daemons, Note + HTML Sync)"
  },
  @{
    Name = "Multi-Agent Notebook Content Writing Manual.lnk"
    Py   = Join-Path $PSScriptRoot "docs_gui\docs_hub_gui.py"
    Ico  = Join-Path $PSScriptRoot "docs_gui\docs_app.ico"
    Dir  = Join-Path $PSScriptRoot "docs_gui"
    Desc = "Multi-Agent Notebook Content Writing Manual (Content Writing, Universal Rules & Dedicated Rules)"
  }
)

foreach ($s in $shortcuts) {
  $lnkPath = Join-Path $PSScriptRoot $s.Name
  $sc = $wsh.CreateShortcut($lnkPath)
  $sc.TargetPath = $pyw
  $sc.Arguments = "`"$($s.Py)`""
  $sc.WorkingDirectory = $s.Dir
  $sc.IconLocation = "$($s.Ico),0"
  $sc.Description = $s.Desc
  $sc.Save()
  Write-Output "Created: $lnkPath -> $pyw $($s.Py)"
}
