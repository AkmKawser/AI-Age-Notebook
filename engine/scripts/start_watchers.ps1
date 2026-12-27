# Start the repository watchers silently in the background (safe to re-run; single-instance locked)
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_universal_rules.py`"" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_github_autopush.py`"" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_rules_gate.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_diagram_store.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_diagram_overlap.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_agent_activity.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_architecture.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_documentation.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_standards_sync.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_sheet_drive_sync.py`" --watch" -WindowStyle Hidden
Write-Output "Started all 10 repository watchers (single-instance locked)."
