<#
.SYNOPSIS
    Build local del .exe con PyInstaller (para probar antes de push)
.DESCRIPTION
    Compila el ejecutable standalone localmente. Requiere Python + PyInstaller instalados.
#>

param(
    [switch]$Clean,
    [switch]$Portable
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Write-Host "`n🔨 BUILD LOCAL - OPTIMIZADOR PC UNIVERSAL`n" -ForegroundColor Cyan

$projectDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$srcDir = Join-Path $projectDir "src"
$distDir = Join-Path $srcDir "dist"
$buildDir = Join-Path $srcDir "build"

# Limpiar builds anteriores
if ($Clean -or $Portable) {
    Write-Host "🧹 Limpiando builds anteriores..." -ForegroundColor Yellow
    if (Test-Path $distDir) { Remove-Item $distDir -Recurse -Force }
    if (Test-Path $buildDir) { Remove-Item $buildDir -Recurse -Force }
    if (Test-Path (Join-Path $projectDir "OptimizadorPC_Portable")) {
        Remove-Item (Join-Path $projectDir "OptimizadorPC_Portable") -Recurse -Force
    }
}

# Verificar Python
try {
    $pyVersion = python --version 2>&1
    Write-Host "✅ Python: $pyVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python no encontrado en PATH" -ForegroundColor Red
    exit 1
}

# Verificar PyInstaller
try {
    python -c "import PyInstaller" 2>$null
    Write-Host "✅ PyInstaller disponible" -ForegroundColor Green
} catch {
    Write-Host "📦 Instalando PyInstaller..." -ForegroundColor Yellow
    python -m pip install --upgrade pyinstaller
}

# Compilar
Write-Host "`n🔨 Compilando ejecutable..." -ForegroundColor Cyan

$pyInstallerArgs = @(
    '--name=OptimizadorPC',
    '--onefile',
    '--windowed',
    '--clean',
    '--noconfirm',
    '--add-data=.;src',
    '--hidden-import=tkinter',
    '--hidden-import=tkinter.ttk',
    '--hidden-import=tkinter.filedialog',
    '--hidden-import=tkinter.scrolledtext',
    '--hidden-import=winreg',
    '--hidden-import=ctypes',
    '--hidden-import=platform',
    '--hidden-import=subprocess',
    '--hidden-import=threading',
    '--hidden-import=json',
    '--hidden-import=datetime',
    '--hidden-import=os',
    '--hidden-import=sys',
    'main.py'
)

Set-Location $srcDir
$exitCode = python -m PyInstaller $pyInstallerArgs

if ($LASTEXITCODE -ne 0) {
    Write-Host "`n❌ Error en compilación (código: $LASTEXITCODE)" -ForegroundColor Red
    exit $LASTEXITCODE
}

$exePath = Join-Path $distDir "OptimizadorPC.exe"
if (-not (Test-Path $exePath)) {
    Write-Host "❌ Ejecutable no encontrado en $exePath" -ForegroundColor Red
    exit 1
}

$sizeMB = [math]::Round((Get-Item $exePath).Length / 1MB, 1)
Write-Host "`n✅ ¡Compilación exitosa!" -ForegroundColor Green
Write-Host "📦 Ejecutable: $exePath ($sizeMB MB)" -ForegroundColor Green

# Crear versión portable si se pide
if ($Portable) {
    Write-Host "`n📁 Creando versión portable..." -ForegroundColor Cyan

    $portableDir = Join-Path $projectDir "OptimizadorPC_Portable"
    if (Test-Path $portableDir) { Remove-Item $portableDir -Recurse -Force }

    New-Item -ItemType Directory -Path $portableDir | Out-Null
    Copy-Item $exePath (Join-Path $portableDir "OptimizadorPC.exe")

    # Copiar launchers
    foreach ($f in "launch.py", "OptimizadorPC.bat", "OptimizadorPC.ps1", "README.md", "LICENSE") {
        $src = Join-Path $projectDir $f
        if (Test-Path $src) { Copy-Item $src $portableDir }
    }

    # RUN.bat
    @"
@echo off
chcp 65001 >nul
title Optimizador PC Universal - Portable
OptimizadorPC.exe
pause
"@ | Set-Content (Join-Path $portableDir "RUN_OPTIMIZER.bat") -Encoding UTF8

    # ZIP
    $zipPath = Join-Path $projectDir "OptimizadorPC_Portable.zip"
    if (Test-Path $zipPath) { Remove-Item $zipPath -Force }
    Compress-Archive -Path $portableDir -DestinationPath $zipPath -Force

    Write-Host "✅ Portable: $portableDir" -ForegroundColor Green
    Write-Host "✅ ZIP: $zipPath" -ForegroundColor Green
}

Write-Host "`n🎉 Build completado. Prueba con:`n" -ForegroundColor Cyan
Write-Host "   $exePath --detect-only" -ForegroundColor Gray
Write-Host "   $exePath --auto" -ForegroundColor Gray
Write-Host "   $exePath  # GUI" -ForegroundColor Gray