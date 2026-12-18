# Installs the usage skills, the "lean" Codex profile and one block of AGENTS.md rules.
# Running it twice changes nothing. Anything of yours that differs is backed up first.
# Your config.toml is never touched. Works in Windows PowerShell 5.1 and PowerShell 7.
$ErrorActionPreference = 'Stop'

$src = $PSScriptRoot
$tag = 'astra-6.3-usage-fix'
$userHome = if ($env:USERPROFILE) { $env:USERPROFILE } else { $HOME }
$skillsDir = Join-Path $userHome '.agents/skills'
$backupDir = Join-Path $userHome '.agents/skills-backup'
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $userHome '.codex' }
$stamp = (Get-Date -Format 'yyyyMMdd-HHmmss') + "-$PID"
$begin = "<!-- BEGIN $tag -->"
$end = "<!-- END $tag -->"
$utf8 = New-Object System.Text.UTF8Encoding $false

function Get-TreeSum([string]$dir) {
  $root = (Resolve-Path -LiteralPath $dir).ProviderPath.TrimEnd('\', '/')
  $lines = Get-ChildItem -LiteralPath $root -Recurse -File -Force | Sort-Object FullName | ForEach-Object {
    $_.FullName.Substring($root.Length).Replace('\', '/') + ' ' + (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash
  }
  return ($lines -join "`n")
}

function Test-SameFile([string]$a, [string]$b) {
  if (-not (Test-Path -LiteralPath $b -PathType Leaf)) { return $false }
  return (Get-FileHash -LiteralPath $a -Algorithm SHA256).Hash -eq (Get-FileHash -LiteralPath $b -Algorithm SHA256).Hash
}

New-Item -ItemType Directory -Force -Path $skillsDir, $codexHome | Out-Null

Write-Host "Skills -> $skillsDir"
foreach ($dir in Get-ChildItem -LiteralPath (Join-Path $src 'skills') -Directory | Sort-Object Name) {
  $dest = Join-Path $skillsDir $dir.Name
  if (Test-Path -LiteralPath $dest -PathType Container) {
    if ((Get-TreeSum $dir.FullName) -eq (Get-TreeSum $dest)) {
      Write-Host "  = $($dir.Name) (up to date)"
      continue
    }
  }
  if (Test-Path -LiteralPath $dest) {
    $bk = Join-Path $backupDir $stamp
    New-Item -ItemType Directory -Force -Path $bk | Out-Null
    Move-Item -LiteralPath $dest -Destination (Join-Path $bk $dir.Name)
    Write-Host "  moved your old $($dir.Name) to $(Join-Path $bk $dir.Name)"
  }
  Copy-Item -LiteralPath $dir.FullName -Destination $dest -Recurse
  Write-Host "  + $($dir.Name)"
}

$profileSrc = Join-Path $src 'config/lean.config.toml'
$profilePath = Join-Path $codexHome 'lean.config.toml'
Write-Host "Profile -> $profilePath"
if (Test-SameFile $profileSrc $profilePath) {
  Write-Host '  = up to date'
} else {
  if (Test-Path -LiteralPath $profilePath) {
    Copy-Item -LiteralPath $profilePath -Destination "$profilePath.bak-$tag-$stamp"
    Write-Host "  backed up your old profile -> $profilePath.bak-$tag-$stamp"
  }
  [System.IO.File]::WriteAllBytes($profilePath, [System.IO.File]::ReadAllBytes($profileSrc))
  Write-Host '  + lean.config.toml'
}

$agents = Join-Path $codexHome 'AGENTS.md'
Write-Host "AGENTS.md rules -> $agents"
$nl = "`n"
$keep = New-Object System.Collections.Generic.List[string]
$old = $null
if (Test-Path -LiteralPath $agents -PathType Leaf) {
  $old = [System.IO.File]::ReadAllText($agents)
  if ($old.Contains("`r`n")) { $nl = "`r`n" }
  $skip = $false
  foreach ($line in ($old -split "`r?`n")) {
    if ($line -eq $begin) {
      if ($keep.Count -gt 0 -and $keep[$keep.Count - 1].Trim() -eq '') { $keep.RemoveAt($keep.Count - 1) }
      $skip = $true; continue
    }
    if ($line -eq $end) { $skip = $false; continue }
    if (-not $skip) { $keep.Add($line) }
  }
  while ($keep.Count -gt 0 -and $keep[$keep.Count - 1].Trim() -eq '') { $keep.RemoveAt($keep.Count - 1) }
  if ($keep.Count -gt 0) { $keep.Add('') }
}
$rules = [System.IO.File]::ReadAllText((Join-Path $src 'AGENTS.md')).TrimEnd("`r", "`n") -split "`r?`n"
$all = @($keep) + @($begin) + @($rules) + @($end)
$new = ($all -join $nl) + $nl
if ($null -ne $old -and $old -ceq $new) {
  Write-Host '  = up to date'
} else {
  if ($null -ne $old) {
    Copy-Item -LiteralPath $agents -Destination "$agents.bak-$tag-$stamp"
    Write-Host "  backed up your AGENTS.md -> $agents.bak-$tag-$stamp"
  }
  [System.IO.File]::WriteAllText($agents, $new, $utf8)
  Write-Host '  rules block written (your own lines stay)'
}

if (Test-Path -LiteralPath (Join-Path $codexHome 'AGENTS.override.md')) {
  Write-Host ''
  Write-Host "Note: $(Join-Path $codexHome 'AGENTS.override.md') exists. Codex reads it instead of AGENTS.md,"
  Write-Host 'so the rules block is not used until you move your rules out of it.'
}

Write-Host ''
Write-Host 'Done. Start Codex with:  codex -p lean'
Write-Host 'First step, in Codex:   $usage-report'
