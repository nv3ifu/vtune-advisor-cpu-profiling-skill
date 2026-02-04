param(
    [string]$Target,
    [switch]$Codex,
    [switch]$Claude,
    [switch]$Cursor,
    [switch]$Kimi,
    [switch]$AllAgents,
    [switch]$Uninstall
)

$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path

$codexPath = Join-Path $HOME ".codex\skills\vtune-advisor-cpu-profiling"
$claudePath = Join-Path $HOME ".claude\skills\vtune-advisor-cpu-profiling"
$cursorRulesDir = Join-Path $HOME ".cursor\rules"
$cursorFile = Join-Path $cursorRulesDir "vtune-advisor-cpu-profiling.md"
$kimiPath = Join-Path $HOME ".config\agents\skills\vtune-advisor-cpu-profiling"

function Copy-Skill($dest) {
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    Copy-Item -Force (Join-Path $root "SKILL.md") $dest
    Copy-Item -Recurse -Force (Join-Path $root "examples") $dest
    Copy-Item -Recurse -Force (Join-Path $root "tools") $dest
}

if ($AllAgents) { $Codex = $Claude = $Cursor = $Kimi = $true }

if ($Uninstall) {
    if ($Target) { Remove-Item -Recurse -Force $Target -ErrorAction SilentlyContinue }
    if ($Codex) { Remove-Item -Recurse -Force $codexPath -ErrorAction SilentlyContinue }
    if ($Claude) { Remove-Item -Recurse -Force $claudePath -ErrorAction SilentlyContinue }
    if ($Kimi) { Remove-Item -Recurse -Force $kimiPath -ErrorAction SilentlyContinue }
    if ($Cursor) { Remove-Item -Force $cursorFile -ErrorAction SilentlyContinue }
    Write-Host "Uninstall completed."
    exit 0
}

if ($Target) {
    Copy-Skill $Target
    Write-Host "Installed to $Target"
    exit 0
}

if (-not ($Codex -or $Claude -or $Cursor -or $Kimi)) {
    $Codex = $true
}

if ($Codex) {
    Copy-Skill $codexPath
    Write-Host "Installed to Codex: $codexPath"
}
if ($Claude) {
    Copy-Skill $claudePath
    Write-Host "Installed to Claude: $claudePath"
}
if ($Kimi) {
    Copy-Skill $kimiPath
    Write-Host "Installed to Kimi: $kimiPath"
}
if ($Cursor) {
    New-Item -ItemType Directory -Force -Path $cursorRulesDir | Out-Null
    Copy-Item -Force (Join-Path $root "SKILL.md") $cursorFile
    Write-Host "Installed to Cursor rules: $cursorFile"
}
