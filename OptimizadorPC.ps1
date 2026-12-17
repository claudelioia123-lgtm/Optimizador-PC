<#
.SYNOPSIS
    Optimizador PC Universal - PowerShell Launcher
.DESCRIPTION
    Launches the Universal PC Optimizer with proper admin rights handling
#>

param(
    [switch]$ForceAdmin,
    [switch]$NoAdmin
)

# UTF-8 encoding
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Write-Host "`n╔══════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║                    🚀 OPTIMIZADOR PC UNIVERSAL                ║" -ForegroundColor Cyan
Write-Host "║                         v2.0.0                                 ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

# Check Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python detectado: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python no encontrado en PATH" -ForegroundColor Red
    Write-Host "   Instala Python desde https://python.org o Microsoft Store" -ForegroundColor Yellow
    Read-Host "Presiona Enter para salir"
    exit 1
}

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$launcher = Join-Path $scriptDir "launch.py"

if (-not (Test-Path $launcher)) {
    Write-Host "❌ No se encuentra launch.py en $scriptDir" -ForegroundColor Red
    Read-Host "Presiona Enter para salir"
    exit 1
}

Write-Host "📂 Directorio: $scriptDir`n"

# Check admin rights
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if ($NoAdmin) {
    Write-Host "⚠️  Modo sin administrador forzado" -ForegroundColor Yellow
    python $launcher
    exit 0
}

if ($isAdmin -or $ForceAdmin) {
    if ($isAdmin) {
        Write-Host "🛡️  Ejecutando con permisos de ADMINISTRADOR`n" -ForegroundColor Green
    }
    python $launcher
} else {
    Write-Host "⚠️  Sin permisos de administrador" -ForegroundColor Yellow
    Write-Host "   Algunas optimizaciones estarán limitadas`n" -ForegroundColor Yellow

    $choice = Read-Host "Opciones: [1] Ejecutar limitado  [2] Reintentar como admin (recomendado)  [3] Cancelar"

    switch ($choice) {
        '2' {
            Write-Host "`n🔄 Relanzando como administrador..." -ForegroundColor Cyan
            Start-Process powershell -ArgumentList "-File `"$PSCommandPath`" -ForceAdmin" -Verb RunAs
        }
        '1' {
            Write-Host "`nContinuando sin permisos de administrador..." -ForegroundColor Yellow
            python $launcher
        }
        default {
            Write-Host "Cancelado." -ForegroundColor Gray
        }
    }
}