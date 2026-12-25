# Renames the local folder System-Design to AI-Age-Notebook. Run it once, after quitting the Claude app,
# Antigravity and any File Explorer window on this folder. Safe to run again.
$ErrorActionPreference = 'Stop'
$base = 'C:\Users\USER\Documents\.MYGITHUB'
$old = "$base\System-Design"
$new = "$base\AI-Age-Notebook"
Set-Location $base
[Environment]::CurrentDirectory = $base

function Write-Step($n, $text) { Write-Host ("[{0,-4}] {1}/4  {2}" -f ('#' * $n), $n, $text) }

if (Test-Path $new) {
    Write-Step 2 "The folder is already renamed."
} else {
    Write-Step 1 "Stopping the project watchers"
    Get-CimInstance Win32_Process |
        Where-Object { $_.Name -match '^pythonw?\.exe$' -and $_.CommandLine -match 'engine\\scripts\\watch_' } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    Start-Sleep -Seconds 2
    Write-Step 2 "Renaming the folder"
    try {
        Rename-Item -LiteralPath $old -NewName 'AI-Age-Notebook'
    } catch {
        & "$old\engine\scripts\start_watchers.ps1"
        Write-Host "Not renamed: a program still has the folder open. Close it and run this again. Nothing changed."
        exit 1
    }
}

# A link at the old path keeps the startup shortcuts and other tools working.
if (-not (Test-Path $old)) { New-Item -ItemType Junction -Path $old -Target $new | Out-Null }

Write-Step 3 "Updating the local paths inside the files"
$code = @'
import re, subprocess
files = subprocess.run(["git", "grep", "-lE", "MYGITHUB.{1,4}System-Design", "--", ".", ":!Archived", ":!chat/chatLog.md",
                        ":!engine/scripts/finish_folder_rename.ps1"], capture_output=True, text=True, encoding="utf-8").stdout.split()
for f in files:
    data = open(f, "rb").read()
    open(f, "wb").write(re.sub(rb"(MYGITHUB[\\/]{1,4})System-Design", rb"\1AI-Age-Notebook", data))
print("      updated", len(files), "files")
'@
Set-Location $new
$code | python -X utf8 -

Write-Step 4 "Starting the watchers again"
& "$new\engine\scripts\start_watchers.ps1"
Write-Host "Done. Open $new in Claude and Antigravity."
