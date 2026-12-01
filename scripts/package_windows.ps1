$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
Push-Location $projectRoot
try {
    python -m PyInstaller --clean --noconfirm packaging\spark.spec
    if ($LASTEXITCODE -ne 0) {
        throw "PyInstaller failed with exit code $LASTEXITCODE."
    }

    $appPath = Join-Path $projectRoot "dist\SPARK\SPARK.exe"
    if (-not (Test-Path -LiteralPath $appPath -PathType Leaf)) {
        throw "The packaged SPARK executable was not created at $appPath."
    }

    $compiler = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if ($compiler) {
        & $compiler.Source packaging\spark.iss
        if ($LASTEXITCODE -ne 0) {
            throw "Inno Setup failed with exit code $LASTEXITCODE."
        }
        Write-Host "Created the installer under dist\installer."
    } else {
        Write-Host "Created dist\SPARK. Install Inno Setup and rerun to build the installer."
    }
} finally {
    Pop-Location
}
