param(
  [switch]$Watch,
  [switch]$Once
)
# Poll Google Drive + Google Docs metadata for paired HTML decks and run watch_html_deck_sync.py.
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$cfgPath = Join-Path $repo "engine\state\html_deck_sync_config.json"
$metaPath = Join-Path $repo "engine\state\html_deck_live_meta.json"
$pyScript = Join-Path $repo "engine\scripts\watch_html_deck_sync.py"
$logPath = Join-Path $repo "engine\state\html_deck_sync.log"

function Invoke-LiveScan {
  $cfg = Get-Content $cfgPath -Raw | ConvertFrom-Json
  $env:AGY_ACCOUNT = $cfg.account
  $meta = @{}
  foreach ($pair in $cfg.pairs) {
    $docMod = ""
    $driveMod = ""
    $driveSize = 0
    $hasLink = $false
    $hasPreview = $false

    try {
      $dRaw = gdrive readonly info $pair.doc_id --json 2>$null | Out-String
      if ($dRaw.Trim().StartsWith("{")) {
        $dObj = $dRaw | ConvertFrom-Json
        $docMod = $dObj.modifiedTime
      }
    } catch {}

    if ($pair.drive_html_id) {
      try {
        $hRaw = gdrive readonly info $pair.drive_html_id --json 2>$null | Out-String
        if ($hRaw.Trim().StartsWith("{")) {
          $hObj = $hRaw | ConvertFrom-Json
          $driveMod = $hObj.modifiedTime
          if ($hObj.size) { $driveSize = [int]$hObj.size }
        }
      } catch {}
    }

    try {
      $sLines = gdocs readonly structure $pair.doc_id 2>$null | Select-Object -First 8 | Out-String
      if ($sLines -match "HTML.*Deck|Interactive.*Deck") { $hasLink = $true }
      if ($sLines -match "\[image\]") { $hasPreview = $true }
    } catch {}

    $meta[$pair.code] = @{
      doc_modified   = $docMod
      drive_modified = $driveMod
      drive_size     = $driveSize
      top_has_link   = $hasLink
      top_has_preview = $hasPreview
    }
  }
  $meta | ConvertTo-Json -Depth 4 | Set-Content -Path $metaPath -Encoding UTF8
  python $pyScript --once --meta-json $metaPath
}

if ($Once -or -not $Watch) {
  Invoke-LiveScan
} else {
  $interval = 300
  try {
    $cfg = Get-Content $cfgPath -Raw | ConvertFrom-Json
    if ($cfg.poll_interval_seconds) { $interval = [int]$cfg.poll_interval_seconds }
  } catch {}
  Add-Content -Path $logPath -Value "[$(Get-Date -Format 'yyyy-MM-dd hh:mm:ss tt')] HTML Deck Sync live watcher started (interval=${interval}s)"
  while ($true) {
    try {
      Invoke-LiveScan | Out-Null
    } catch {
      Add-Content -Path $logPath -Value "[$(Get-Date -Format 'yyyy-MM-dd hh:mm:ss tt')] ERROR: $_"
    }
    Start-Sleep -Seconds $interval
  }
}
