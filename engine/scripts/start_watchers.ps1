# Start all 10 repository watchers silently in the background (safe to re-run; single-instance locked)
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_universal_rules.py`"" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_github_autopush.py`"" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_rules_gate.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_diagrams.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_agent_activity.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_architecture.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_documentation.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_sheet_standards.py`" --watch" -WindowStyle Hidden
$pdfRunning = Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -like '*run_pdf_library_watch.ps1*-Watch*' }
if (-not $pdfRunning) {
  Start-Process powershell -ArgumentList "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$repo\engine\scripts\run_pdf_library_watch.ps1`" -Watch" -WindowStyle Hidden
}
$deckRunning = Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -like '*run_html_deck_sync.ps1*-Watch*' }
if (-not $deckRunning) {
  Start-Process powershell -ArgumentList "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$repo\engine\scripts\run_html_deck_sync.ps1`" -Watch" -WindowStyle Hidden
}
Write-Output "Started all 10 repository watchers (8 Python + PDF Book Library Drive Watcher + HTML Deck Sync Watcher)."
