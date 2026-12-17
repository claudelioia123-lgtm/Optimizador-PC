<#
.SYNOPSIS
    Optimizador PC Universal - Instalador estilo "one-liner" para PowerShell
.DESCRIPTION
    Descarga e instala la versión compilada (.exe standalone) desde GitHub Releases.
    No requiere Python instalado.

    Uso rápido (copiar y pegar en PowerShell como admin):
    irm https://raw.githubusercontent.com/TU_USUARIO/Optimizador-PC/main/install.ps1 | iex

    O descargar y ejecutar:
    iwr -useb https://raw.githubusercontent.com/TU_USUARIO/Optimizador-PC/main/install.ps1 | iex

.NOTES
    Requiere: Windows 10/11, PowerShell 5.1+, .NET Framework 4.7.2+
    Permisos: Administrador (para optimizaciones completas)
#>

[CmdletBinding()]
param(
    [Parameter()]
    [string]$InstallPath = "$env:LOCALAPPDATA\OptimizadorPC",

    [Parameter()]
    [switch]$NoShortcut,

    [Parameter()]
    [switch]$NoPath,

    [Parameter()]
    [switch]$RunAfterInstall,

    [Parameter()]
    [string]$GitHubRepo = "claudelioia123-lgtm/Optimizador-PC",

    [Parameter()]
    [string]$ReleaseTag = "latest",

    [Parameter()]
    [switch]$ForceReinstall,

    [Parameter()]
    [switch]$Uninstall
)

# Configuración
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

# Colores
$colors = @{
    Green  = [ConsoleColor]::Green
    Yellow = [ConsoleColor]::Yellow
    Red    = [ConsoleColor]::Red
    Cyan   = [ConsoleColor]::Cyan
    Gray   = [ConsoleColor]::DarkGray
    White  = [ConsoleColor]::White
}

function Write-Color($Message, $Color = 'White', $NoNewline = $false) {
    Write-Host $Message -ForegroundColor $colors[$Color] -NoNewline:$NoNewline
}

function Write-Banner {
    Clear-Host
    Write-Color "`n╔══════════════════════════════════════════════════════════════╗`n" 'Cyan'
    Write-Color "║         🚀 OPTIMIZADOR PC UNIVERSAL - INSTALADOR            ║`n" 'Cyan'
    Write-Color "║                         v2.0.0                                ║`n" 'Cyan'
    Write-Color "╚══════════════════════════════════════════════════════════════╝`n`n" 'Cyan'
}

function Check-Admin {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal] $identity
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Get-LatestRelease {
    param($Repo, $Tag)

    $apiUrl = if ($Tag -eq 'latest') {
        "https://api.github.com/repos/$Repo/releases/latest"
    } else {
        "https://api.github.com/repos/$Repo/releases/tags/$Tag"
    }

    try {
        $headers = @{
            'Accept' = 'application/vnd.github.v3+json'
            'User-Agent' = 'OptimizadorPC-Installer'
        }

        # Try with GitHub token if available (for private repos or rate limits)
        if ($env:GITHUB_TOKEN) {
            $headers['Authorization'] = "token $env:GITHUB_TOKEN"
        }

        $response = Invoke-RestMethod -Uri $apiUrl -Headers $headers -TimeoutSec 30
        return $response
    } catch {
        Write-Error "Error obteniendo release: $_"
        return $null
    }
}

function Find-Asset {
    param($Release)

    # Buscar assets: OptimizadorPC.exe, OptimizadorPC_Portable.zip, etc.
    $preferredPatterns = @(
        'OptimizadorPC.exe',
        'OptimizadorPC_Portable.zip',
        'OptimizadorPC-*.exe',
        'OptimizadorPC_*.zip'
    )

    foreach ($pattern in $preferredPatterns) {
        $asset = $Release.assets | Where-Object { $_.name -like $pattern } | Select-Object -First 1
        if ($asset) { return $asset }
    }

    # Si no hay match exacto, tomar el primer .exe o .zip
    $asset = $Release.assets | Where-Object { $_.name -match '\.(exe|zip)$' } | Select-Object -First 1
    return $asset
}

function Download-File {
    param($Url, $OutFile)

    Write-Color "⬇️  Descargando: $($Url.Split('/')[-1])`n" 'Cyan'

    try {
        $wc = New-Object System.Net.WebClient
        $wc.Headers.Add('User-Agent', 'OptimizadorPC-Installer')
        if ($env:GITHUB_TOKEN) {
            $wc.Headers.Add('Authorization', "token $env:GITHUB_TOKEN")
        }

        # Progress bar
        $bytesReceived = 0
        $totalBytes = 0
        Register-ObjectEvent -InputObject $wc -EventName DownloadProgressChanged -Action {
            $global:bytesReceived = $EventArgs.BytesReceived
            $global:totalBytes = $EventArgs.TotalBytesToReceive
        } | Out-Null

        Register-ObjectEvent -InputObject $wc -EventName DownloadFileCompleted -Action {
            $global:downloadComplete = $true
            $global:downloadError = $EventArgs.Error
        } | Out-Null

        $wc.DownloadFileTaskAsync($Url, $OutFile).Wait()

        if ($global:downloadError) {
            throw $global:downloadError
        }

        Write-Color "✅ Descarga completada`n" 'Green'
        return $true
    } catch {
        Write-Color "❌ Error descargando: $_`n" 'Red'
        return $false
    }
}

function Extract-Zip {
    param($ZipPath, $DestPath)

    Write-Color "📦 Extrayendo...`n" 'Cyan'

    try {
        if ($PSVersionTable.PSVersion.Major -ge 5) {
            Expand-Archive -Path $ZipPath -DestinationPath $DestPath -Force
        } else {
            $shell = New-Object -ComObject Shell.Application
            $zip = $shell.NameSpace($ZipPath)
            $dest = $shell.NameSpace($DestPath)
            $dest.CopyHere($zip.Items(), 0x10)
            Start-Sleep -Seconds 2
        }
        Write-Color "✅ Extraído correctamente`n" 'Green'
        return $true
    } catch {
        Write-Color "❌ Error extrayendo: $_`n" 'Red'
        return $false
    }
}

function Create-Shortcut {
    param($TargetPath, $ShortcutName = "Optimizador PC Universal")

    try {
        $desktop = [Environment]::GetFolderPath('Desktop')
        $shortcutPath = Join-Path $desktop "$ShortcutName.lnk"

        $shell = New-Object -ComObject WScript.Shell
        $shortcut = $shell.CreateShortcut($shortcutPath)
        $shortcut.TargetPath = $TargetPath
        $shortcut.WorkingDirectory = Split-Path $TargetPath
        $shortcut.Description = "Optimizador PC Universal - Optimiza tu PC automáticamente"
        $shortcut.IconLocation = $TargetPath
        $shortcut.Save()

        Write-Color "🔗 Acceso directo creado en Escritorio`n" 'Green'
    } catch {
        Write-Color "⚠️ No se pudo crear acceso directo: $_`n" 'Yellow'
    }
}

function Add-ToPath {
    param($PathToAdd)

    try {
        $currentPath = [Environment]::GetEnvironmentVariable('Path', 'User')
        if ($currentPath -notlike "*$PathToAdd*") {
            $newPath = "$currentPath;$PathToAdd"
            [Environment]::SetEnvironmentVariable('Path', $newPath, 'User')
            Write-Color "📂 Añadido al PATH de usuario`n" 'Green'

            # Refrescar para la sesión actual
            $env:Path = "$env:Path;$PathToAdd"
        }
    } catch {
        Write-Color "⚠️ No se pudo añadir al PATH: $_`n" 'Yellow'
    }
}

function Uninstall-Optimizador {
    param($InstallPath)

    Write-Color "`n🗑️  Desinstalando Optimizador PC...`n`n" 'Yellow'

    # Eliminar carpeta
    if (Test-Path $InstallPath) {
        Remove-Item $InstallPath -Recurse -Force -ErrorAction SilentlyContinue
        Write-Color "✅ Carpeta eliminada: $InstallPath`n" 'Green'
    }

    # Eliminar acceso directo
    $desktop = [Environment]::GetFolderPath('Desktop')
    $shortcuts = Get-ChildItem $desktop -Filter "Optimizador PC*.lnk" -ErrorAction SilentlyContinue
    foreach ($sc in $shortcuts) {
        Remove-Item $sc.FullName -Force
        Write-Color "✅ Acceso directo eliminado: $($sc.Name)`n" 'Green'
    }

    # Nota: No eliminamos del PATH automáticamente por seguridad
    Write-Color "`n✅ Desinstalación completada`n" 'Green'
    Write-Color "Nota: Si añadiste al PATH, elimina manualmente: $InstallPath`n" 'Gray'
}

function Invoke-Install {
    Write-Banner

    # Verificar admin
    $isAdmin = Check-Admin
    if (-not $isAdmin) {
        Write-Color "⚠️  No eres administrador. Algunas optimizaciones estarán limitadas.`n" 'Yellow'
        Write-Color "   Recomendado: Clic derecho en PowerShell → 'Ejecutar como administrador'`n`n" 'Yellow'
    } else {
        Write-Color "🛡️  Ejecutando como ADMINISTRADOR`n`n" 'Green'
    }

    # Desinstalar si se pide
    if ($Uninstall) {
        Uninstall-Optimizador -InstallPath $InstallPath
        return
    }

    # Verificar si ya existe
    $exePath = Join-Path $InstallPath "OptimizadorPC.exe"
    if (Test-Path $exePath -and -not $ForceReinstall) {
        Write-Color "✅ Ya instalado en: $InstallPath`n" 'Green'
        if ($RunAfterInstall) {
            Write-Color "🚀 Ejecutando...`n`n" 'Cyan'
            & $exePath
        }
        return
    }

    # Obtener release
    Write-Color "🔍 Buscando última versión en GitHub...`n" 'Cyan'
    $release = Get-LatestRelease -Repo $GitHubRepo -Tag $ReleaseTag

    if (-not $release) {
        Write-Color "❌ No se pudo obtener release. Verifica el repositorio: $GitHubRepo`n" 'Red'
        Write-Color "   Asegúrate de haber subido un release con el .exe compilado`n" 'Yellow'
        return
    }

    Write-Color "📋 Release: $($release.tag_name) - $($release.name)`n" 'Cyan'

    $asset = Find-Asset -Release $release
    if (-not $asset) {
        Write-Color "❌ No se encontró asset descargable (.exe o .zip) en el release`n" 'Red'
        Write-Color "   Assets disponibles: $($release.assets.name -join ', ')`n" 'Yellow'
        return
    }

    Write-Color "📦 Asset: $($asset.name) ($([math]::Round($asset.size/1MB, 1)) MB)`n" 'Cyan'

    # Crear directorio
    if (-not (Test-Path $InstallPath)) {
        New-Item -ItemType Directory -Path $InstallPath -Force | Out-Null
    }

    # Descargar
    $tempFile = Join-Path $env:TEMP "$($asset.name)"
    if (-not (Download-File -Url $asset.browser_download_url -OutFile $tempFile)) {
        return
    }

    # Procesar según tipo
    if ($asset.name -like '*.zip') {
        if (-not (Extract-Zip -ZipPath $tempFile -DestPath $InstallPath)) {
            return
        }
        # Buscar el .exe dentro
        $exeFiles = Get-ChildItem $InstallPath -Filter "*.exe" -Recurse
        if ($exeFiles.Count -eq 1) {
            $exePath = $exeFiles[0].FullName
        } elseif ($exeFiles.Count -gt 1) {
            $exePath = ($exeFiles | Where-Object { $_.Name -eq 'OptimizadorPC.exe' }).FullName
            if (-not $exePath) { $exePath = $exeFiles[0].FullName }
        }
    } else {
        # Es .exe directo
        $destExe = Join-Path $InstallPath "OptimizadorPC.exe"
        Move-Item $tempFile $destExe -Force
        $exePath = $destExe
    }

    if (-not (Test-Path $exePath)) {
        Write-Color "❌ No se encontró el ejecutable tras la instalación`n" 'Red'
        return
    }

    Write-Color "`n✅ Instalado correctamente en: $exePath`n" 'Green'

    # Acceso directo
    if (-not $NoShortcut) {
        Create-Shortcut -TargetPath $exePath
    }

    # PATH
    if (-not $NoPath) {
        Add-ToPath -PathToAdd $InstallPath
    }

    # Ejecutar
    if ($RunAfterInstall) {
        Write-Color "`n🚀 Ejecutando Optimizador PC...`n`n" 'Cyan'
        & $exePath
    } else {
        Write-Color "`n🎉 ¡Instalación completada!`n" 'Green'
        Write-Color "   Ejecuta: `n" 'White'
        Write-Color "   - Desde Escritorio: Doble clic en 'Optimizador PC Universal'`n" 'Gray'
        if (-not $NoPath) {
            Write-Color "   - Desde terminal: `OptimizadorPC` (nueva ventana PowerShell)`n" 'Gray'
        }
        Write-Color "   - Directo: `$env:LOCALAPPDATA\OptimizadorPC\OptimizadorPC.exe`n" 'Gray'
    }
}

# ==================== EJECUCIÓN ====================
try {
    Invoke-Install
} catch {
    Write-Color "`n❌ Error fatal: $_`n" 'Red'
    if ($PSVersionTable.PSVersion.Major -ge 7) {
        Write-Color "$($_.ScriptStackTrace)`n" 'Red'
    }
    exit 1
}
