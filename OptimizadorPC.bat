@echo off
chcp 65001 >nul
title Optimizador PC Universal

echo.
echo  ╔══════════════════════════════════════════════════════════════╗
echo  ║                    🚀 OPTIMIZADOR PC UNIVERSAL                ║
echo  ║                         v2.0.0                                 ║
echo  ╚══════════════════════════════════════════════════════════════╝
echo.

:: Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python no encontrado en PATH
    echo    Instala Python desde https://python.org o Microsoft Store
    echo.
    pause
    exit /b 1
)

:: Get script directory
set "SCRIPT_DIR=%~dp0"
set "LAUNCHER=%SCRIPT_DIR%launch.py"

:: Check if launch.py exists
if not exist "%LAUNCHER%" (
    echo ❌ No se encuentra launch.py en %SCRIPT_DIR%
    pause
    exit /b 1
)

echo ✅ Python detectado
echo 📂 Directorio: %SCRIPT_DIR%
echo.

:: Check for admin
net session >nul 2>&1
if %errorLevel% == 0 (
    echo 🛡️  Ejecutando con permisos de ADMINISTRADOR
    echo.
    python "%LAUNCHER%"
) else (
    echo ⚠️  Sin permisos de administrador
    echo    Algunas optimizaciones estarán limitadas
    echo.
    echo Opciones:
    echo   1. Ejecutar de todos modos (funcionalidad limitada)
    echo   2. Reintentar como administrador (recomendado)
    echo   3. Cancelar
    echo.
    set /p "CHOICE=Seleccione (1/2/3): "

    if "%CHOICE%"=="2" (
        echo 🔄 Relanzando como administrador...
        powershell -Command "Start-Process python -ArgumentList '%LAUNCHER%' -Verb RunAs"
        exit /b 0
    ) else if "%CHOICE%"=="1" (
        echo.
        python "%LAUNCHER%"
    ) else (
        echo Cancelado.
    )
)

echo.
pause