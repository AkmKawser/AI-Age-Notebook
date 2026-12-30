# Live Google Drive PDF Library Watcher runner (uses bare PowerShell gdrive credentials).
# Reads watched folder IDs from engine/state/pdf_library_watch_config.json, scans PDFs only,
# and feeds the result into engine/scripts/watch_pdf_library.py --import-json.
param(
  [string]$Account = "kawserreading@gmail.com"
)
$env:AGY_ACCOUNT = $Account
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$cfgPath = Join-Path $repo "engine\state\pdf_library_watch_config.json"
$tmpJson = Join-Path $repo "engine\state\pdf_library_scan_tmp.json"
$cfg = Get-Content -Raw $cfgPath | ConvertFrom-Json
$out = @()

function Scan-PdfFolder([string]$id, [string]$rel, [string]$rootId, [string]$rootLabel, [string]$subject) {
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
          Scan-PdfFolder $it.id $sub $rootId $rootLabel $subject
        } elseif ($it.mimeType -eq "application/pdf" -or $it.name -match '\.pdf$') {
          $script:out += [pscustomobject]@{
            id           = $it.id
            name         = $it.name
            rel_dir      = $rel
            root_id      = $rootId
            root_label   = $rootLabel
            subject      = $subject
            size         = "$($it.size)"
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

foreach ($f in $cfg.folders) {
  Write-Output "Scanning $($f.label) ($($f.id)) [PDF only]..."
  Scan-PdfFolder $f.id "" $f.id $f.label $f.subject
}

$out | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 $tmpJson
python (Join-Path $repo "engine\scripts\watch_pdf_library.py") --import-json $tmpJson
Remove-Item -ErrorAction SilentlyContinue $tmpJson
