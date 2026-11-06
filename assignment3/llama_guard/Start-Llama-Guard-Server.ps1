$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$WorkspaceRoot = Split-Path -Parent $ProjectRoot
$RuntimeRoot = Join-Path $WorkspaceRoot 'lg'
$ServerExe = Join-Path $RuntimeRoot 'runtime\llama-server.exe'
$ModelFile = Join-Path $RuntimeRoot 'model\Llama-Guard-3-1B.Q8_0.gguf'
if (-not (Test-Path -LiteralPath $ServerExe)) { throw "llama.cpp server missing: $ServerExe" }
if (-not (Test-Path -LiteralPath $ModelFile)) { throw "Llama Guard weights missing: $ModelFile" }
& $ServerExe -m $ModelFile --host 127.0.0.1 --port 11435 --alias llama-guard3-1b-q8 -c 4096 -t 6
