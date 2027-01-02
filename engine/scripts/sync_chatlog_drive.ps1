# Sync Git-ignored local chat/ folder with Google Drive 'Chatlog (never delete)' (Rule 174).
# Pure ASCII PowerShell 5.1 script calling bare gdrive CLI directly.
param(
  [switch]$Upload,
  [switch]$Download,
  [switch]$Check
)
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$chatDir = Join-Path $repo "chat"
$chatLog = Join-Path $chatDir "chatLog.md"
$stateFile = Join-Path $repo "engine\state\chatlog_drive_sync.json"
$folderId = "1THPThpFC3lfHU2H-59Yo-fZPUQp7UR_T"
$env:AGY_ACCOUNT = "kawserreading@gmail.com"

if ($Check) {
  if ((Test-Path $chatLog) -and ((Get-Item $chatLog).Length -gt 0)) {
    Write-Output "OK: local chatlog present ($chatLog, $((Get-Item $chatLog).Length) bytes)"
    exit 0
  }
  Write-Output "MISSING LOCAL CHATLOG (Rule 174 MANDATORY STOP):"
  Write-Output "  Expected: $chatLog"
  Write-Output "  Google Drive: https://drive.google.com/drive/folders/$folderId"
  Write-Output "  Run: powershell -NoProfile -ExecutionPolicy Bypass -File engine\scripts\sync_chatlog_drive.ps1 -Download"
  exit 1
}

if (-not (Get-Command gdrive -ErrorAction SilentlyContinue)) {
  Write-Error "'gdrive' CLI not found on PATH."
  exit 2
}

function Get-RemoteMap {
  $raw = gdrive readonly ls $folderId --max 100 --json 2>&1
  if ($LASTEXITCODE -ne 0) { throw "gdrive ls failed: $($raw -join ' ')" }
  $txt = ($raw -join "`n").Trim()
  $map = @{}
  if (-not $txt) { return $map }
  $parsed = $txt | ConvertFrom-Json
  $items = if ($parsed -is [array]) { $parsed } elseif ($parsed.files) { $parsed.files } else { @() }
  foreach ($it in $items) {
    if ($it.mimeType -ne "application/vnd.google-apps.folder") {
      $map[$it.name] = $it.id
    }
  }
  return $map
}

if ($Upload) {
  if (-not (Test-Path $chatDir)) { Write-Error "chat/ directory not found."; exit 1 }
  $files = Get-ChildItem -Path $chatDir -File
  $remote = Get-RemoteMap
  $synced = @{}
  foreach ($f in $files) {
    if ($remote.ContainsKey($f.Name)) {
      $fid = $remote[$f.Name]
      gdrive mutate update $fid $f.FullName | Out-Null
      if ($LASTEXITCODE -ne 0) { Write-Error "Failed updating $($f.Name)"; exit 1 }
      Write-Output "UPDATED: $($f.Name) ($($f.Length) bytes) -> Drive $fid"
      $synced[$f.Name] = @{ id = $fid; size = $f.Length }
    } else {
      $out = gdrive mutate upload $f.FullName --parent $folderId 2>&1
      if ($LASTEXITCODE -ne 0) { Write-Error "Failed uploading $($f.Name): $out"; exit 1 }
      Write-Output "UPLOADED: $($f.Name) ($($f.Length) bytes) -> Drive folder $folderId"
      $synced[$f.Name] = @{ id = ""; size = $f.Length }
    }
    Start-Sleep -Milliseconds 1500
  }
  $state = @{
    updated_at = (Get-Date -Format "yyyy-MM-dd hh:mm:ss tt")
    drive_folder_id = $folderId
    account = "kawserreading@gmail.com"
    files = $synced
  }
  $json = $state | ConvertTo-Json -Depth 4
  [System.IO.File]::WriteAllText($stateFile, $json, [System.Text.UTF8Encoding]::new($false))
  exit 0
}

if ($Download) {
  New-Item -ItemType Directory -Force -Path $chatDir | Out-Null
  $remote = Get-RemoteMap
  if ($remote.Count -eq 0) { Write-Error "No files in Google Drive folder $folderId"; exit 1 }
  foreach ($kv in $remote.GetEnumerator()) {
    $dest = Join-Path $chatDir $kv.Key
    gdrive readonly download $kv.Value --out $dest | Out-Null
    if ($LASTEXITCODE -ne 0) { Write-Error "Failed downloading $($kv.Key)"; exit 1 }
    Write-Output "DOWNLOADED: $($kv.Key) -> $dest ($((Get-Item $dest).Length) bytes)"
    Start-Sleep -Milliseconds 1500
  }
  exit 0
}

Write-Output "Usage: sync_chatlog_drive.ps1 -Upload | -Download | -Check"
exit 1
