# Start both GitHub sync watchers silently in the background (safe to re-run; single-instance locked)
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_universal_rules.py`"" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_github_autopush.py`"" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_rules_gate.py`" --watch" -WindowStyle Hidden
Start-Process pythonw -ArgumentList "`"$repo\engine\scripts\watch_icons.py`" --watch" -WindowStyle Hidden
Write-Output "Started the universal-rules, autopush, rules-gate and icon-store watchers (single-instance locked)."
