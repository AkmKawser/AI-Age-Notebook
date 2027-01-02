# Live Google Drive PDF Library Watcher runner (multi-account via bare PowerShell gdrive CLI).
# Reads watched folder IDs + per-folder accounts from engine/state/pdf_library_watch_config.json,
# scans PDFs only, logs every run to engine/state/pdf_library_watch.log (12h AM/PM),
# and feeds the result into engine/scripts/watch_pdf_library.py --import-json.
param(
  [string]$DefaultAccount = "kawserrabbi3@gmail.com",
  [switch]$Watch
)
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$cfgPath = Join-Path $repo "engine\state\pdf_library_watch_config.json"
$tmpJson = Join-Path $repo "engine\state\pdf_library_scan_tmp.json"
$logPath = Join-Path $repo "engine\state\pdf_library_watch.log"

function Write-WatchLog([string]$msg) {
  $stamp = Get-Date -Format "yyyy-MM-dd hh:mm:ss tt"
  $line = "[$stamp] $msg"
  Add-Content -Path $logPath -Value $line -Encoding UTF8
  Write-Output $msg
}

function Scan-PdfFolder([string]$id, [string]$rel, [string]$rootId, [string]$rootLabel, [string]$subject, [string]$subsection, [string]$account, [int]$depth = 0) {
  if ($depth -gt 3) { return }
  $env:AGY_ACCOUNT = $account
  $lastErr = ""
  for ($a = 1; $a -le 3; $a++) {
    $raw = gdrive readonly ls $id --max 200 --json 2>&1
    if ($LASTEXITCODE -eq 0) {
      $txt = ($raw -join "`n").Trim()
      if (-not $txt) { return }
      $parsed = $txt | ConvertFrom-Json
      $files = if ($parsed -is [array]) { $parsed } elseif ($parsed.files) { $parsed.files } else { @() }
      Start-Sleep -Milliseconds 300
      foreach ($it in $files) {
        if ($it.mimeType -eq "application/vnd.google-apps.folder") {
          if ($it.name -match '-(master|main)$|^node_modules$|^(2\.COURSE|0\.COURSES|\.\[vest\])') { continue }
          $sub = if ($rel) { "$rel/$($it.name)" } else { $it.name }
          $script:folders += [pscustomobject]@{
            id           = $it.id
            name         = $it.name
            rel_dir      = $sub
            root_id      = $rootId
            root_label   = $rootLabel
            account      = $account
            subject      = $subject
            subsection   = $subsection
            createdTime  = "$($it.createdTime)"
            modifiedTime = "$($it.modifiedTime)"
            is_folder    = $true
          }
          Scan-PdfFolder $it.id $sub $rootId $rootLabel $subject $subsection $account ($depth + 1)
        } elseif ($it.mimeType -eq "application/pdf" -or $it.name -match '\.pdf$') {
          $script:out += [pscustomobject]@{
            id           = $it.id
            name         = $it.name
            rel_dir      = $rel
            root_id      = $rootId
            root_label   = $rootLabel
            account      = $account
            subject      = $subject
            subsection   = $subsection
            size         = "$($it.size)"
            createdTime  = "$($it.createdTime)"
            modifiedTime = "$($it.modifiedTime)"
            is_folder    = $false
          }
        }
      }
      return
    }
    $lastErr = ($raw -join " ").Trim()
    if ($lastErr -match "RATE_LIMIT|rateLimitExceeded|403") {
      $wait = 8 * $a
      Write-WatchLog "[WARN] Rate limit on '$rel' ($id) - retry $a/3 in ${wait}s"
      Start-Sleep -Seconds $wait
    } else {
      $script:scanErrors++
      Write-WatchLog "[ERROR] gdrive failed on '$rel' ($id): $lastErr"
      return
    }
  }
  $script:scanErrors++
  Write-WatchLog "[ERROR] Exhausted retries on '$rel' ($id): $lastErr"
}

function Invoke-OnePdfScan {
  $pluginBin = Join-Path $env:USERPROFILE ".gemini\antigravity\plugin_bin\gdrive"
  if ((-not (Get-Command gdrive -ErrorAction SilentlyContinue)) -and (Test-Path (Join-Path $pluginBin "gdrive.exe"))) {
    $env:PATH = "$pluginBin;$env:PATH"
  }
  if (-not (Get-Command gdrive -ErrorAction SilentlyContinue)) {
    Write-WatchLog "[ERROR] 'gdrive' CLI not found on PATH - live scan requires Antigravity/plugin environment."
    return
  }
  $sw = [System.Diagnostics.Stopwatch]::StartNew()
  $cfg = Get-Content -Raw $cfgPath | ConvertFrom-Json
  $script:out = @()
  $script:folders = @()
  $script:scanErrors = 0
  foreach ($f in $cfg.folders) {
    $acct = if ($f.account) { $f.account } else { $DefaultAccount }
    $subsec = if ($f.subsection) { $f.subsection } else { $f.label }
    Write-WatchLog "Scanning $($f.label) ($($f.id)) [$acct | $($f.subject) -> $subsec]..."
    Scan-PdfFolder $f.id "" $f.id $f.label $f.subject $subsec $acct
  }
  $sw.Stop()
  if ($script:out.Count -eq 0 -or $script:scanErrors -gt 0) {
    Write-WatchLog "[ABORT] Found $($script:out.Count) PDFs with $($script:scanErrors) error(s) in $([int]$sw.Elapsed.TotalSeconds)s - snapshot NOT overwritten."
    return
  }
  $script:out | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 $tmpJson
  $pyOut = python (Join-Path $repo "engine\scripts\watch_pdf_library.py") --import-json $tmpJson 2>&1 | Out-String
  Write-WatchLog $pyOut.Trim()
  Remove-Item -ErrorAction SilentlyContinue $tmpJson
  Write-WatchLog "[OK] Live scan finished in $([int]$sw.Elapsed.TotalSeconds)s ($($script:out.Count) PDFs)."

  # Auto cross-check tracked books against Artificial Intelligence Index 2027 _NoteSourcesDB (Book -> Written Notes + HTML Coverage)
  $tmpXlsx = Join-Path $repo "engine\state\ai_sheet_cov_tmp.xlsx"
  $env:AGY_ACCOUNT = "kawserreading@gmail.com"
  gdrive readonly export 1uT0dggweXPYVQ0SkoLJtqhGOrgRGnbVx7dJYEOVa6YM $tmpXlsx --format xlsx 2>&1 | Out-Null
  if ($LASTEXITCODE -eq 0 -and (Test-Path $tmpXlsx)) {
    $covOut = python (Join-Path $repo "engine\scripts\sync_book_note_coverage.py") --xlsx $tmpXlsx 2>&1 | Out-String
    Write-WatchLog $covOut.Trim()
    Remove-Item -ErrorAction SilentlyContinue $tmpXlsx
  } else {
    Write-WatchLog "[WARN] Could not export Artificial Intelligence Index 2027 for coverage check - running --html-only."
    python (Join-Path $repo "engine\scripts\sync_book_note_coverage.py") --html-only | Out-Null
  }
}

if ($Watch) {
  $cfg = Get-Content -Raw $cfgPath | ConvertFrom-Json
  $interval = if ($cfg.poll_seconds) { [int]$cfg.poll_seconds } else { 300 }
  Write-WatchLog "PDF Library Watcher daemon started (interval=${interval}s)..."
  while ($true) {
    try { Invoke-OnePdfScan } catch { Write-WatchLog "[ERROR] $_" }
    Start-Sleep -Seconds $interval
  }
} else {
  Invoke-OnePdfScan
}
