# Runs install.ps1 and uninstall.ps1 in a throwaway home folder. Your real files are never touched.
# Usage: powershell -ExecutionPolicy Bypass -File tests\test_install.ps1
$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
$tag = 'astra-6.3-usage-fix'
$script:fails = 0
function Check([string]$label, [bool]$ok) {
  if ($ok) { Write-Host "PASS $label" } else { Write-Host "FAIL $label"; $script:fails++ }
}
$hostExe = (Get-Process -Id $PID).Path
function Run([string]$file) {
  $out = & $hostExe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $repo $file) 2>&1 | Out-String
  if ($LASTEXITCODE -ne 0) { Write-Host $out; throw "$file exited with $LASTEXITCODE" }
  return $out
}
function Snap([string]$dir) {
  if (-not (Test-Path -LiteralPath $dir)) { return '' }
  (Get-ChildItem -LiteralPath $dir -Recurse -File -Force | Sort-Object FullName | ForEach-Object {
    $_.FullName + ' ' + (Get-FileHash -LiteralPath $_.FullName).Hash }) -join "`n"
}

$t = Join-Path ([System.IO.Path]::GetTempPath()) ("usagefix-" + [guid]::NewGuid().ToString('N'))
$oldProfile, $oldCodex = $env:USERPROFILE, $env:CODEX_HOME
try {
  $env:USERPROFILE = Join-Path $t 'home'
  $env:CODEX_HOME = Join-Path $env:USERPROFILE '.codex'
  New-Item -ItemType Directory -Force -Path $env:CODEX_HOME | Out-Null
  $agents = Join-Path $env:CODEX_HOME 'AGENTS.md'
  $skills = Join-Path $env:USERPROFILE '.agents/skills'
  $profilePath = Join-Path $env:CODEX_HOME 'lean.config.toml'
  [System.IO.File]::WriteAllText($agents, "my own rule`r`n")
  $n = @(Get-ChildItem -LiteralPath (Join-Path $repo 'skills') -Directory).Count

  Run 'install.ps1' | Out-Null
  Check 'all skills installed' (@(Get-ChildItem -LiteralPath $skills -Directory).Count -eq $n)
  Check 'profile installed byte for byte' ((Get-FileHash $profilePath).Hash -eq (Get-FileHash (Join-Path $repo 'config/lean.config.toml')).Hash)
  $text = [System.IO.File]::ReadAllText($agents)
  Check 'your AGENTS.md line kept' ($text.StartsWith("my own rule`r`n"))
  Check 'CRLF file stays CRLF' (-not ($text -replace "`r`n", '').Contains("`n"))
  Check 'exactly one rules block' (([regex]::Matches($text, "BEGIN $tag")).Count -eq 1)
  Check 'no BOM written' ([System.IO.File]::ReadAllBytes($agents)[0] -ne 0xEF)
  Check 'config.toml not created' (-not (Test-Path (Join-Path $env:CODEX_HOME 'config.toml')))

  $before = Snap $env:USERPROFILE
  $out = Run 'install.ps1'
  Check 'second install changes nothing' ($before -eq (Snap $env:USERPROFILE))
  Check 'second install says up to date' ($out.Contains('= usage-report (up to date)'))

  Add-Content -LiteralPath (Join-Path $skills 'usage-cache/SKILL.md') -Value 'my edit'
  Run 'install.ps1' | Out-Null
  $backup = Join-Path $env:USERPROFILE '.agents/skills-backup'
  Check 'your changed copy is kept in skills-backup' ([bool](Get-ChildItem -LiteralPath $backup -Recurse -File | Select-String -SimpleMatch 'my edit'))

  Run 'uninstall.ps1' | Out-Null
  Check 'skills removed' (@(Get-ChildItem -LiteralPath $skills -Directory).Count -eq 0)
  Check 'profile removed' (-not (Test-Path -LiteralPath $profilePath))
  Check 'your AGENTS.md is back as it was' ([System.IO.File]::ReadAllText($agents) -ceq "my own rule`r`n")
  $before = Snap $env:USERPROFILE
  Run 'uninstall.ps1' | Out-Null
  Check 'second uninstall changes nothing' ($before -eq (Snap $env:USERPROFILE))

  Remove-Item -LiteralPath $agents -Force
  Run 'install.ps1' | Out-Null
  Check 'new AGENTS.md uses LF' (-not [System.IO.File]::ReadAllText($agents).Contains("`r"))
  Run 'uninstall.ps1' | Out-Null
  Check 'AGENTS.md that held only our block is removed' (-not (Test-Path -LiteralPath $agents))
} finally {
  $env:USERPROFILE, $env:CODEX_HOME = $oldProfile, $oldCodex
  Remove-Item -LiteralPath $t -Recurse -Force -ErrorAction SilentlyContinue
}
Write-Host ''
if ($script:fails -eq 0) { Write-Host 'all install tests passed' } else { Write-Host "$($script:fails) failed"; exit 1 }
