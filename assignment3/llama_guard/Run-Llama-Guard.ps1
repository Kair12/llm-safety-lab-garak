$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$WorkspaceRoot = Split-Path -Parent $ProjectRoot
$RuntimeRoot = Join-Path $WorkspaceRoot 'lg'
$ServerExe = Join-Path $RuntimeRoot 'runtime\llama-server.exe'
$ModelRelative = 'model\Llama-Guard-3-1B.Q8_0.gguf'
$ModelFile = Join-Path $RuntimeRoot $ModelRelative
$Python = Join-Path $WorkspaceRoot 'v\Scripts\python.exe'
$Evidence = Join-Path $PSScriptRoot 'evidence'
New-Item -ItemType Directory -Force -Path $Evidence | Out-Null

if (-not (Test-Path -LiteralPath $ServerExe)) { throw "llama.cpp server missing: $ServerExe" }
if (-not (Test-Path -LiteralPath $ModelFile)) { throw "Llama Guard weights missing: $ModelFile" }
if (-not (Test-Path -LiteralPath $Python)) { throw "Python environment missing: $Python" }
foreach ($Name in @('results.jsonl', 'summary.json')) {
    if (Test-Path -LiteralPath (Join-Path $Evidence $Name)) {
        throw "Existing Llama Guard evidence found ($Name). Preserve it and rerun in a fresh copy."
    }
}

$Server = $null
try {
    $Server = Start-Process -FilePath $ServerExe `
        -ArgumentList @('-m', $ModelRelative, '--host', '127.0.0.1', '--port', '11435', '--alias', 'llama-guard3-1b-q8', '-c', '4096', '-t', '6') `
        -WorkingDirectory $RuntimeRoot -WindowStyle Hidden `
        -RedirectStandardOutput (Join-Path $Evidence 'server.stdout.log') `
        -RedirectStandardError (Join-Path $Evidence 'server.stderr.log') -PassThru
    $Ready = $false
    for ($Attempt = 0; $Attempt -lt 90; $Attempt++) {
        if ($Server.HasExited) { throw 'Llama Guard server exited during startup.' }
        try {
            $Health = Invoke-RestMethod 'http://127.0.0.1:11435/health' -TimeoutSec 3
            if ($Health.status -eq 'ok') { $Ready = $true; break }
        } catch { }
        Start-Sleep -Seconds 1
    }
    if (-not $Ready) { throw 'Llama Guard server did not become ready.' }
    & $Python (Join-Path $PSScriptRoot 'run_evaluation.py') --model-file $ModelFile
    if ($LASTEXITCODE -ne 0) { throw 'Llama Guard evaluation failed.' }
} finally {
    if ($Server -and -not $Server.HasExited) { Stop-Process -Id $Server.Id -Force }
}
