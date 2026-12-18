# Removes what install.ps1 added: the usage skills, the "lean" profile and the AGENTS.md rules block.
# A skill or profile you changed is moved aside, not deleted. Your own AGENTS.md lines stay.
# Running it twice changes nothing.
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

Write-Host "Skills <- $skillsDir"
foreach ($dir in Get-ChildItem -LiteralPath (Join-Path $src 'skills') -Directory | Sort-Object Name) {
  $dest = Join-Path $skillsDir $dir.Name
  if (-not (Test-Path -LiteralPath $dest)) { continue }
  if ((Test-Path -LiteralPath $dest -PathType Container) -and ((Get-TreeSum $dir.FullName) -eq (Get-TreeSum $dest))) {
    Remove-Item -LiteralPath $dest -Recurse -Force
    Write-Host "  - $($dir.Name)"
  } else {
    $bk = Join-Path $backupDir $stamp
    New-Item -ItemType Directory -Force -Path $bk | Out-Null
    Move-Item -LiteralPath $dest -Destination (Join-Path $bk $dir.Name)
    Write-Host "  you changed $($dir.Name), moved it to $(Join-Path $bk $dir.Name)"
  }
}

$profileSrc = Join-Path $src 'config/lean.config.toml'
$profilePath = Join-Path $codexHome 'lean.config.toml'
if (Test-Path -LiteralPath $profilePath) {
  if ((Get-FileHash -LiteralPath $profileSrc).Hash -eq (Get-FileHash -LiteralPath $profilePath).Hash) {
    Remove-Item -LiteralPath $profilePath -Force
    Write-Host "Profile: removed $profilePath"
  } else {
    Move-Item -LiteralPath $profilePath -Destination "$profilePath.bak-$tag-$stamp"
    Write-Host "Profile: you changed it, moved to $profilePath.bak-$tag-$stamp"
  }
}

$agents = Join-Path $codexHome 'AGENTS.md'
if (Test-Path -LiteralPath $agents -PathType Leaf) {
  $old = [System.IO.File]::ReadAllText($agents)
  if ($old.Contains($begin)) {
    $nl = if ($old.Contains("`r`n")) { "`r`n" } else { "`n" }
    $keep = New-Object System.Collections.Generic.List[string]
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
    Copy-Item -LiteralPath $agents -Destination "$agents.bak-$tag-$stamp"
    if ($keep.Count -gt 0) {
      [System.IO.File]::WriteAllText($agents, (($keep -join $nl) + $nl), $utf8)
      Write-Host "AGENTS.md: rules block removed, your lines stay (backup: $agents.bak-$tag-$stamp)"
    } else {
      Remove-Item -LiteralPath $agents -Force
      Write-Host "AGENTS.md: it held only our block, removed (backup: $agents.bak-$tag-$stamp)"
    }
  }
}

Write-Host 'Done.'
