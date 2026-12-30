# Live Google Drive PDF Library Watcher runner (multi-account via bare PowerShell gdrive CLI).
# Reads watched folder IDs + per-folder accounts from engine/state/pdf_library_watch_config.json,
# scans PDFs only, and feeds the result into engine/scripts/watch_pdf_library.py --import-json.
param(
  [string]$DefaultAccount = "kawserrabbi3@gmail.com",
  [switch]$Watch
)
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$cfgPath = Join-Path $repo "engine\state\pdf_library_watch_config.json"
$tmpJson = Join-Path $repo "engine\state\pdf_library_scan_tmp.json"

function Scan-PdfFolder([string]$id, [string]$rel, [string]$rootId, [string]$rootLabel, [string]$subject, [string]$account) {
  $env:AGY_ACCOUNT = $account
  for ($a = 1; $a -le 4; $a++) {
    $raw = gdrive readonly ls $id --max 200 --json 2>&1
    if ($LASTEXITCODE -eq 0) {
      $parsed = ($raw -join "`n") | ConvertFrom-Json
      $files = if ($parsed -is [array]) { $parsed } elseif ($parsed.files) { $parsed.files } else { @() }
      Start-Sleep -Milliseconds 900
      foreach ($it in $files) {
        if ($it.mimeType -eq "application/vnd.google-apps.folder") {
          if ($it.name -eq "An-Illustrated-Guide-To-AI-Agents-main") { continue }
          $sub = if ($rel) { "$rel/$($it.name)" } else { $it.name }
          Scan-PdfFolder $it.id $sub $rootId $rootLabel $subject $account
        } elseif ($it.mimeType -eq "application/pdf" -or $it.name -match '\.pdf$') {
          $script:out += [pscustomobject]@{
            id           = $it.id
            name         = $it.name
            rel_dir      = $rel
            root_id      = $rootId
            root_label   = $rootLabel
            account      = $account
            subject      = $subject
            size         = "$($it.size)"
            createdTime  = "$($it.createdTime)"
            modifiedTime = "$($it.modifiedTime)"
            is_folder    = $false
          }
        }
      }
      return
    }
    Start-Sleep -Seconds (15 * $a)
  }
}

function Invoke-OnePdfScan {
  $cfg = Get-Content -Raw $cfgPath | ConvertFrom-Json
  $script:out = @()
  foreach ($f in $cfg.folders) {
    $acct = if ($f.account) { $f.account } else { $DefaultAccount }
    Write-Output "Scanning $($f.label) ($($f.id)) [$acct · PDF only]..."
    Scan-PdfFolder $f.id "" $f.id $f.label $f.subject $acct
  }
  $script:out | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 $tmpJson
  python (Join-Path $repo "engine\scripts\watch_pdf_library.py") --import-json $tmpJson
  Remove-Item -ErrorAction SilentlyContinue $tmpJson
}

if ($Watch) {
  $cfg = Get-Content -Raw $cfgPath | ConvertFrom-Json
  $interval = if ($cfg.poll_seconds) { [int]$cfg.poll_seconds } else { 300 }
  Write-Output "PDF Library Watcher running every ${interval}s..."
  while ($true) {
    try { Invoke-OnePdfScan } catch { Write-Output "[ERROR] $_" }
    Start-Sleep -Seconds $interval
  }
} else {
  Invoke-OnePdfScan
}
