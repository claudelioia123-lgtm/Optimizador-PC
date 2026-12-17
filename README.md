# 🚀 Optimizador PC Universal v2.0

**Optimizador universal para laptops y PCs de escritorio** que detecta automáticamente tu hardware y aplica las mejores optimizaciones para gaming, rendimiento y estabilidad.

## ⚡ Instalación Rápida (Un Comando)

### Opción A: Desde GitHub Releases (Recomendado - Sin Python)
```powershell # Copia y pega en PowerShell COMO ADMINISTRADOR:

irm https://raw.githubusercontent.com/claudelioia123-lgtm/Optimizador-PC/main/install.ps1 | iex
```

### Opción B: Versión Portable (Solo descargar y ejecutar)
```powershell # Descarga el .exe directo del último release:

# https://github.com/claudelioia123-lgtm/Optimizador-PC/releases/latest
```

### Opción C: Desde Código Fuente (Requiere Python 3.8+)
```powershell
git clone https://github.com/claudelioia123-lgtm/Optimizador-PC.git
cd Optimizador-PC
python launch.py
```

---

## ✨ Características Principales

### 🔍 Detección Automática de Hardware
- **CPU**: Modelo, núcleos, hilos, frecuencia, fabricante (Intel/AMD)
- **GPU**: Tarjetas NVIDIA, AMD, Intel integrada, VRAM, versión de driver
- **RAM**: Capacidad total, velocidad, tipo
- **Almacenamiento**: SSD/HDD, modelo, capacidad, tipo de medio
- **Tipo de equipo**: Laptop vs Desktop (afecta estrategias de optimización)

### 📖 Modo Guiado (Paso a Paso)
- Recomendaciones personalizadas según tu hardware
- Explicaciones claras de cada optimización
- Tú decides qué aplicar y cuándo
- Ideal para aprender y tener control total

### ⚡ Modo Automático
- Aplica todas las optimizaciones seleccionadas de una vez
- Barra de progreso en tiempo real
- Crea punto de restauración automático (opcional)
- Resumen detallado al finalizar

### 🎯 Optimizaciones Incluidas

| Categoría | Optimizaciones |
|-----------|----------------|
| **Energía** | Plan Alto Rendimiento (Laptop) / Ultimate Performance (Desktop) |
| **Gráficos** | NVIDIA: Power Management=Max Performance, Texture Filtering=Performance<br>AMD: Anti-Lag, Power Profile=Performance<br>Intel: Desactivar ahorro energía, máxima memoria compartida |
| **RAM** | Archivo de paginación optimizado, prioridad de programas |
| **Sistema** | Desactivar telemetría, optimizar Game Mode/Xbox, limpiar temporales, efectos visuales, programas de inicio |
| **Red** | Flush DNS, reset Winsock, TCP CUBIC congestion control |
| **Almacenamiento** | TRIM en SSD, desactivar Superfetch/SysMain, desfragmentar HDD |
| **CPU** | Desactivar Core Parking (Desktop), habilitar HPET |

---

## 🛠️ Para Desarrolladores: Cómo Publicar en GitHub

### 1. Crear repositorio en GitHub
```bash
# En GitHub web: New repository → "Optimizador-PC" → Public
# NO inicialices con README, .gitignore ni licencia (ya existen)
```

### 2. Subir el código
```bash
cd Optimizador-PC
git init
git add .
git commit -m "feat: initial release v2.0.0"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/Optimizador-PC.git
git push -u origin main
```

### 3. Crear primer Release (compila el .exe automáticamente)
```bash
# Opción A: Via Git tag (trigger automático)
git tag v2.0.0
git push origin v2.0.0

# Opción B: Via GitHub Actions manual
# Ve a Actions → Build & Release → Run workflow → version: v2.0.0
```

### 4. Actualizar install.ps1 con tu usuario
Edita `install.ps1` línea 37:
```powershell
[string]$GitHubRepo = "TU_USUARIO/Optimizador-PC",
```
Cambia `TU_USUARIO` por tu usuario de GitHub.

### 5. Probar instalación
```powershell
# En PowerShell COMO ADMIN:
irm https://raw.githubusercontent.com/TU_USUARIO/Optimizador-PC/main/install.ps1 | iex
```

---

## 📁 Estructura del Proyecto

```
Optimizador-PC/
├── install.ps1                 # Instalador one-liner (estilo debloat)
├── launch.py                   # Launcher principal (verifica admin)
├── OptimizadorPC.bat           # Launcher Windows Batch
├── OptimizadorPC.ps1           # Launcher PowerShell local
├── verify_install.py           # Script de verificación
├── build_exe.py                # Script compilar .exe manual
├── requirements.txt            # Dependencias (stdlib only)
├── README.md                   # Este archivo
├── LICENSE                     # MIT License
├── .gitignore
├── .github/
│   └── workflows/
│       └── build.yml           # GitHub Actions: compila .exe y crea release
└── src/
    ├── __init__.py
    ├── main.py                 # Punto de entrada / clase principal
    ├── hardware_detector.py    # Detección de hardware (WMI)
    ├── optimization_engine.py  # Motor de reglas de optimización
    ├── tweak_executor.py       # Ejecución real de ajustes (registry, CMD, PS)
    └── gui.py                  # Interfaz gráfica (tkinter, tema oscuro)
```

---

## 💻 Modos de Uso (CLI)

```cmd
# Solo detectar hardware (JSON)
OptimizadorPC.exe --detect-only

# Optimización automática completa
OptimizadorPC.exe --auto

# Exportar reporte JSON
OptimizadorPC.exe --export-report reporte.json

# Modo CLI interactivo
OptimizadorPC.exe --cli

# GUI (por defecto)
OptimizadorPC.exe
```

---

## ⚠️ Notas Importantes

### Permisos de Administrador
- **Requeridos para**: Cambios de registro HKLM, servicios, powercfg, bcdedit, defrag, limpieza Windows Temp/Prefetch
- **Sin admin**: Funciona pero saltará optimizaciones que requieren elevación

### Laptops vs Desktops
| Optimización | Laptop | Desktop |
|--------------|--------|---------|
| Overclock CPU/GPU | ❌ No recomendado (térmico) | ✅ Seguro con guía |
| Undervolting | ✅ Recomendado (ThrottleStop/Ryzen Controller) | Opcional |
| Core Parking | ✅ Mantener (ahorro batería) | ❌ Desactivar |
| Ultimate Performance | ❌ No disponible | ✅ Recomendado |

### Puntos de Restauración
Siempre se recomienda crear uno antes de la optimización automática. El programa ofrece hacerlo por ti.

---

## 🤝 Contribuir
1. Fork del proyecto
2. Crea rama feature (`git checkout -b feature/nueva-optimizacion`)
3. Commit cambios (`git commit -am 'Añade optimización X'`)
4. Push (`git push origin feature/nueva-optimizacion`)
5. Pull Request

## 📝 Licencia
MIT License - Libre para uso personal y comercial.

---

**Desarrollado con ❤️ para la comunidad PC Master Race** 🖥️🎮
