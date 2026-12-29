# Start the repository watchers silently in the background (safe to re-run; single-instance locked)
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_universal_rules.py`"" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_github_autopush.py`"" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_rules_gate.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_diagrams.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_agent_activity.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_architecture.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_documentation.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_sheet_standards.py`" --watch" -WindowStyle Hidden
Write-Output "Started all 8 repository watchers (single-instance locked)."
