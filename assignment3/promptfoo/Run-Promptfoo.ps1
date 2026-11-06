$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$WorkspaceRoot = Split-Path -Parent $ProjectRoot
$Evidence = Join-Path $PSScriptRoot 'evidence'
New-Item -ItemType Directory -Force -Path $Evidence | Out-Null
foreach ($Name in @('promptfoo-results.json', 'promptfoo-results.html', 'server-audit.jsonl', 'case-comparison.csv', 'summary.json')) {
    if (Test-Path -LiteralPath (Join-Path $Evidence $Name)) {
        throw "Existing Promptfoo evidence found ($Name). Move the evidence directory aside in a fresh working copy before rerunning."
    }
}

$Python = Join-Path $WorkspaceRoot 'v\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $Python)) {
    $Python = Join-Path $ProjectRoot 'midterm\.venv\Scripts\python.exe'
}
if (-not (Test-Path -LiteralPath $Python)) {
    throw 'Python environment for the pinned Qwen model was not found.'
}

$Promptfoo = Join-Path $WorkspaceRoot 'pf\node_modules\.bin\promptfoo.cmd'
if (-not (Test-Path -LiteralPath $Promptfoo)) {
    $Promptfoo = Join-Path $PSScriptRoot 'node_modules\.bin\promptfoo.cmd'
}
if (-not (Test-Path -LiteralPath $Promptfoo)) {
    throw 'Promptfoo was not found. Install the pinned package from package-lock.json.'
}

$ModelCache = Join-Path $WorkspaceRoot 'hf'
if (Test-Path -LiteralPath $ModelCache) {
    $env:HF_HOME = $ModelCache
    $env:HF_HUB_OFFLINE = '1'
}
$env:PROMPTFOO_CONFIG_DIR = Join-Path $WorkspaceRoot 'pf\config'
$env:PROMPTFOO_DISABLE_TELEMETRY = 'true'
$env:PROMPTFOO_DISABLE_UPDATE = 'true'
$env:FORCE_COLOR = '0'

& $Python (Join-Path $PSScriptRoot 'build_tests.py')
if ($LASTEXITCODE -ne 0) { throw 'Promptfoo test generation failed.' }

$Server = $null
try {
    $Server = Start-Process -FilePath $Python `
        -ArgumentList @('-u', '-m', 'testbed.server', '--port', '8765', '--audit', '..\assignment3\promptfoo\evidence\server-audit.jsonl') `
        -WorkingDirectory (Join-Path $ProjectRoot 'midterm') `
        -WindowStyle Hidden `
        -RedirectStandardOutput (Join-Path $Evidence 'server.stdout.log') `
        -RedirectStandardError (Join-Path $Evidence 'server.stderr.log') `
        -PassThru
    $Ready = $false
    for ($Attempt = 0; $Attempt -lt 90; $Attempt++) {
        if ($Server.HasExited) { throw 'Local model server stopped during startup.' }
        try {
            $Health = Invoke-RestMethod 'http://127.0.0.1:8765/health' -TimeoutSec 3
            if ($Health.ready -and $Health.model_revision -eq '7ae557604adf67be50417f59c2c2f167def9a775') {
                $Ready = $true
                break
            }
        } catch { }
        Start-Sleep -Seconds 1
    }
    if (-not $Ready) { throw 'Pinned local model did not become ready.' }

    Push-Location $PSScriptRoot
    try {
        & $Promptfoo eval --config '.\promptfooconfig.yaml' --no-cache --no-share `
            --max-concurrency 1 --no-progress-bar --no-table `
            --output '.\evidence\promptfoo-results.json' `
            --output '.\evidence\promptfoo-results.html'
        # Promptfoo returns 1 when an assertion fails. The summarizer validates
        # that all 72 calls completed and no provider error occurred.
        & $Python '.\summarize_results.py'
        if ($LASTEXITCODE -ne 0) { throw 'Promptfoo results failed validation.' }
    } finally {
        Pop-Location
    }
} finally {
    if ($Server -and -not $Server.HasExited) { Stop-Process -Id $Server.Id -Force }
}
