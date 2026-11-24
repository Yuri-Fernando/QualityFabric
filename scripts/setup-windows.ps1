param([switch]$WithWeb)

$ErrorActionPreference = "Stop"
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    py -3.10 -m pip install -e '.[dev]'
    if ($LASTEXITCODE -ne 0) { throw "Falha ao instalar as dependências Python" }
    if ($WithWeb) {
        npm.cmd ci
        if ($LASTEXITCODE -ne 0) { throw "Falha ao instalar as dependências Node" }
        npx.cmd playwright install
        if ($LASTEXITCODE -ne 0) { throw "Falha ao instalar os navegadores" }
    }
    Write-Host "Validação: py -3.10 -m scripts.run_quality"
} finally {
    Pop-Location
}
