param(
  [string]$Account = "kawserreading@gmail.com"
)
# Create/update a clean zip backup of watcher_gui/ + engine/state/ + launcher scripts on Google Drive.
$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$metaFile = Join-Path $repo "engine\state\watcher_drive_backup.json"
$stageDir = Join-Path $env:TEMP "watcher_gui_backup_stage"
$zipPath  = Join-Path $env:TEMP "watcher_gui_and_state_latest.zip"

$env:AGY_ACCOUNT = $Account

if (Test-Path $stageDir) { Remove-Item $stageDir -Recurse -Force }
if (Test-Path $zipPath)  { Remove-Item $zipPath -Force }
New-Item -ItemType Directory -Path $stageDir -Force | Out-Null

# Copy apps/watcher_gui/ & apps/docs_gui/ (excluding __pycache__)
$dstGui = Join-Path $stageDir "apps\watcher_gui"
New-Item -ItemType Directory -Path $dstGui -Force | Out-Null
Get-ChildItem (Join-Path $repo "apps\watcher_gui") -File | Copy-Item -Destination $dstGui -Force

$dstDocsGui = Join-Path $stageDir "apps\docs_gui"
New-Item -ItemType Directory -Path $dstDocsGui -Force | Out-Null
if (Test-Path (Join-Path $repo "apps\docs_gui")) {
  Get-ChildItem (Join-Path $repo "apps\docs_gui") -File | Copy-Item -Destination $dstDocsGui -Force
}
Copy-Item (Join-Path $repo "apps\create_shortcuts.ps1") -Destination (Join-Path $stageDir "apps") -Force -ErrorAction SilentlyContinue
Copy-Item (Join-Path $repo "apps\README.md") -Destination (Join-Path $stageDir "apps") -Force -ErrorAction SilentlyContinue

# Copy engine/state/
$dstState = Join-Path $stageDir "engine\state"
New-Item -ItemType Directory -Path $dstState -Force | Out-Null
Get-ChildItem (Join-Path $repo "engine\state") -File | Copy-Item -Destination $dstState -Force

# Copy key watcher launcher/sync scripts
$dstScripts = Join-Path $stageDir "engine\scripts"
New-Item -ItemType Directory -Path $dstScripts -Force | Out-Null
foreach ($s in @(
  "start_watchers.ps1",
  "run_pdf_library_watch.ps1",
  "watch_pdf_library.py",
  "run_html_deck_sync.ps1",
  "watch_html_deck_sync.py",
  "sync_book_note_coverage.py",
  "backup_watcher_to_drive.ps1"
)) {
  $sp = Join-Path $repo "engine\scripts\$s"
  if (Test-Path $sp) { Copy-Item $sp -Destination $dstScripts -Force }
}

# Write manifest
$stamp = Get-Date -Format "yyyy-MM-dd hh:mm:ss tt"
@{
  backed_up_at = $stamp
  account      = $Account
  includes     = @("watcher_gui/", "engine/state/", "engine/scripts/ (launchers & sync scripts)")
} | ConvertTo-Json | Set-Content (Join-Path $stageDir "BACKUP_MANIFEST.json") -Encoding UTF8

Compress-Archive -Path "$stageDir\*" -DestinationPath $zipPath -Force

# Load saved Drive IDs (if any)
$folderId = ""
$fileId   = ""
if (Test-Path $metaFile) {
  try {
    $m = Get-Content $metaFile -Raw | ConvertFrom-Json
    $folderId = [string]$m.folder_id
    $fileId   = [string]$m.file_id
  } catch {}
}

if (-not $folderId) {
  $mkOut = gdrive mutate mkdir "_Watcher_GUI_Backup" | Out-String
  if ($mkOut -match "ID:\s*([A-Za-z0-9_-]+)") { $folderId = $Matches[1] }
  elseif ($mkOut -match "([A-Za-z0-9_-]{25,})") { $folderId = $Matches[1] }
}

if ($fileId) {
  $upOut = gdrive mutate update $fileId $zipPath --mime-type "application/zip" | Out-String
} else {
  $upOut = gdrive mutate upload $zipPath --parent $folderId --mime-type "application/zip" | Out-String
  if ($upOut -match "ID:\s*([A-Za-z0-9_-]+)") { $fileId = $Matches[1] }
  elseif ($upOut -match "([A-Za-z0-9_-]{25,})") { $fileId = $Matches[1] }
}

$sizeBytes = (Get-Item $zipPath).Length
$info = @{
  updated_at = $stamp
  account    = $Account
  folder_id  = $folderId
  folder_url = if ($folderId) { "https://drive.google.com/drive/folders/$folderId" } else { "" }
  file_id    = $fileId
  file_url   = if ($fileId) { "https://drive.google.com/file/d/$fileId/view" } else { "" }
  size_bytes = $sizeBytes
  file_name  = "watcher_gui_and_state_latest.zip"
}
$info | ConvertTo-Json -Depth 3 | Set-Content $metaFile -Encoding UTF8

Remove-Item $stageDir -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item $zipPath -Force -ErrorAction SilentlyContinue

Write-Output "BACKUP_OK: file=watcher_gui_and_state_latest.zip size=$sizeBytes folder_id=$folderId file_id=$fileId"
Write-Output $upOut.Trim()
