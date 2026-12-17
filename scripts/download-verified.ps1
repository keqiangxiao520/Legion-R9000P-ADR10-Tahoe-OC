<#
.SYNOPSIS
  根据 upstream/manifest.json 下载上游文件并进行 SHA-256 校验。

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts/download-verified.ps1
  powershell -ExecutionPolicy Bypass -File scripts/download-verified.ps1 -Only airport_rtw89_0.8.0,oclp_ioskywalkfamily_1.2.0
#>
param(
  [string]$Destination,
  [string[]]$Only = @(),
  [switch]$IncludeOptional
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$repoRoot = Split-Path -Parent $PSScriptRoot
if (-not $Destination) { $Destination = Join-Path $repoRoot 'downloads' }
$manifestPath = Join-Path (Join-Path $repoRoot 'upstream') 'manifest.json'
if (-not (Test-Path -LiteralPath $manifestPath)) { throw "Manifest not found: $manifestPath" }
$manifest = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json

New-Item -ItemType Directory -Path $Destination -Force | Out-Null
$failures = @()

foreach ($item in $manifest.items) {
  if ($Only.Count -gt 0) {
    if ($Only -notcontains $item.id -and $Only -notcontains $item.filename) { continue }
  } elseif (-not $IncludeOptional -and -not $item.required) {
    continue
  }

  $target = Join-Path $Destination $item.filename
  if (Test-Path -LiteralPath $target) {
    $existing = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($existing -eq $item.sha256.ToLowerInvariant()) {
      Write-Host "[OK]   $($item.id) already verified: $target"
      continue
    }
    Write-Host "[WARN] $($item.id) exists with unexpected hash, re-downloading."
  }

  $part = $target + '.part'
  if (Test-Path -LiteralPath $part) { Remove-Item -LiteralPath $part -Force }
  $ok = $false
  for ($attempt = 1; $attempt -le 3 -and -not $ok; $attempt++) {
    try {
      Invoke-WebRequest -Uri $item.url -OutFile $part -UseBasicParsing -TimeoutSec 180
      $actual = (Get-FileHash -LiteralPath $part -Algorithm SHA256).Hash.ToLowerInvariant()
      if ($actual -ne $item.sha256.ToLowerInvariant()) {
        throw "SHA-256 mismatch: got $actual, expected $($item.sha256.ToLowerInvariant())"
      }
      Move-Item -LiteralPath $part -Destination $target -Force
      Write-Host "[OK]   $($item.id) -> $target"
      $ok = $true
    } catch {
      if (Test-Path -LiteralPath $part) { Remove-Item -LiteralPath $part -Force }
      if ($attempt -eq 3) {
        Write-Host "[FAIL] $($item.id): $($_.Exception.Message)"
        $failures += $item.id
      } else {
        Start-Sleep -Seconds (2 * $attempt)
      }
    }
  }
}

if ($failures.Count -gt 0) {
  Write-Host "Failed items: $($failures -join ', ')"
  exit 1
}
Write-Host "All requested files verified."
