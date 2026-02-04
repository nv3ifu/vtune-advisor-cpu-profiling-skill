param(
    [Parameter(Mandatory=$true)][string]$App,
    [string[]]$AppArgs = @(),
    [string]$OutDir = ".\analysis_output",
    [string[]]$VTuneAnalyses = @("hotspots", "threading", "uarch-exploration", "memory-access"),
    [string[]]$AdvisorAnalyses = @("survey", "tripcounts", "dependencies"),
    [string]$SearchDir = (Get-Location).Path,
    [string]$FinalizationMode = "fast",
    [switch]$SkipVTune,
    [switch]$SkipAdvisor,
    [switch]$NoParse,
    [switch]$ContinueOnReportError
)

$ErrorActionPreference = 'Stop'

function Test-IsAdmin {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($identity)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

$needsAdmin = $VTuneAnalyses -contains "uarch-exploration" -or $VTuneAnalyses -contains "memory-access"
if ($needsAdmin -and -not (Test-IsAdmin)) {
    Write-Error "Error: 'uarch-exploration' and 'memory-access' require Administrator privileges."
    exit 1
}

if (-not $PSBoundParameters.ContainsKey('ContinueOnReportError')) {
    $ContinueOnReportError = $true
}

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$vtuneDir = Join-Path $OutDir "vtune_reports"
$advisorDir = Join-Path $OutDir "advisor_reports"
$analysisDir = Join-Path $OutDir "analysis"

New-Item -ItemType Directory -Force -Path $vtuneDir | Out-Null
New-Item -ItemType Directory -Force -Path $advisorDir | Out-Null
New-Item -ItemType Directory -Force -Path $analysisDir | Out-Null

function Invoke-VTuneReport {
    param(
        [string]$Report,
        [string]$ResultDir,
        [string]$OutCsv
    )
    $args = @("-report", $Report, "-r", $ResultDir, "-format", "csv", "-report-output", $OutCsv)
    & vtune @args
    if ($LASTEXITCODE -ne 0) {
        $msg = "VTune report '$Report' failed for $ResultDir"
        if ($ContinueOnReportError) { Write-Warning $msg } else { throw $msg }
    }
}

if (-not $SkipVTune) {
    foreach ($analysis in $VTuneAnalyses) {
        $resultDir = Join-Path $vtuneDir ("{0}-{1}" -f $analysis, $timestamp)

        $collectArgs = @("-collect", $analysis, "-result-dir", $resultDir, "-finalization-mode", $FinalizationMode)
        if ($SearchDir) {
            $collectArgs += @("-search-dir", $SearchDir, "-source-search-dir", $SearchDir)
        }
        $collectArgs += "--"
        $collectArgs += $App
        $collectArgs += $AppArgs

        Write-Host "[VTune] Collect $analysis -> $resultDir"
        & vtune @collectArgs
        if ($LASTEXITCODE -ne 0) { throw "VTune collect failed: $analysis" }

        # Always export summary
        $summaryCsv = Join-Path $vtuneDir ("{0}-{1}-summary.csv" -f $analysis, $timestamp)
        Invoke-VTuneReport -Report "summary" -ResultDir $resultDir -OutCsv $summaryCsv

        # Export analysis-specific report (best-effort)
        $extraReports = @()
        switch ($analysis) {
            "hotspots" { $extraReports = @("hotspots", "top-down") }
            "threading" { $extraReports = @("threading", "wait-time") }
            "memory-access" { $extraReports = @("memory-access") }
            "uarch-exploration" { $extraReports = @("top-down") }
            default { }
        }

        foreach ($r in $extraReports) {
            $outCsv = Join-Path $vtuneDir ("{0}-{1}-{2}.csv" -f $analysis, $timestamp, $r)
            Invoke-VTuneReport -Report $r -ResultDir $resultDir -OutCsv $outCsv
        }
    }
}

if (-not $SkipAdvisor) {
    $projectDir = Join-Path $advisorDir ("advisor-{0}" -f $timestamp)
    foreach ($analysis in $AdvisorAnalyses) {
        Write-Host "[Advisor] Collect $analysis -> $projectDir"
        & advisor ("--collect={0}" -f $analysis) ("--project-dir={0}" -f $projectDir) ("--search-dir=src:={0}" -f $SearchDir) "--" $App @AppArgs
        if ($LASTEXITCODE -ne 0) { throw "Advisor collect failed: $analysis" }
    }

    foreach ($analysis in $AdvisorAnalyses) {
        $outCsv = Join-Path $advisorDir ("{0}-{1}.csv" -f $analysis, $timestamp)
        Write-Host "[Advisor] Report $analysis -> $outCsv"
        & advisor ("--report={0}" -f $analysis) ("--project-dir={0}" -f $projectDir) "--format=csv" ("--report-output={0}" -f $outCsv)
        if ($LASTEXITCODE -ne 0) {
            $msg = "Advisor report failed: $analysis"
            if ($ContinueOnReportError) { Write-Warning $msg } else { throw $msg }
        }
    }
}

if (-not $NoParse) {
    $parser = Join-Path (Split-Path -Parent $PSScriptRoot) "tools\vtune_advisor_report.py"
    if (Test-Path $parser) {
        $mdOut = Join-Path $analysisDir "report.md"
        $jsonOut = Join-Path $analysisDir "report.json"
        Write-Host "[Parse] Generating $mdOut and $jsonOut"
        & python $parser --input-dir $OutDir --out-md $mdOut --out-json $jsonOut
        if ($LASTEXITCODE -ne 0) { Write-Warning "Parser failed" }
    } else {
        Write-Warning "Parser not found: $parser"
    }
}

Write-Host "Done. Output: $OutDir"
