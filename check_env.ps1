param()

$ErrorActionPreference = 'Continue'

function Test-Cmd {
    param([string]$Name)
    $cmd = Get-Command $Name -ErrorAction SilentlyContinue
    if ($null -eq $cmd) {
        Write-Host "[X] $Name not found in PATH" -ForegroundColor Red
        return $false
    }
    Write-Host "[OK] $Name found: $($cmd.Source)" -ForegroundColor Green
    return $true
}

Write-Host "========================================"
Write-Host " VTune + Advisor 环境检查 (Windows)"
Write-Host "========================================"

$vtuneOk = Test-Cmd "vtune"
$advisorOk = Test-Cmd "advisor"

if ($vtuneOk) {
    try { & vtune -version | Select-Object -First 3 } catch {}
}
if ($advisorOk) {
    try { & advisor --help | Select-Object -First 3 } catch {}
}

if ($vtuneOk -and $advisorOk) {
    Write-Host "
环境检查通过" -ForegroundColor Green
    exit 0
}

Write-Host "
环境检查未通过，请确认 VTune/Advisor 已安装并加入 PATH" -ForegroundColor Yellow
exit 1
