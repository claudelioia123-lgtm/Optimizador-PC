# 🚀 Quick Start - Publicar en GitHub y Usar

## 1️⃣ Crear Repositorio en GitHub (2 min)

### Via Web:
1. Ve a https://github.com/new
2. **Repository name**: `Optimizador-PC`
3. **Public** ✅
4. **NO** marques: README, .gitignore, License (ya los tienes)
5. **Create repository**

### Via GitHub CLI (si lo tienes):
```bash
gh repo create Optimizador-PC --public --description "🚀 Optimizador PC Universal - Laptop & Desktop optimizer"
```

---

## 2️⃣ Subir tu Código (1 min)

```bash
cd "C:\Users\santiago\OneDrive\Desktop\Optimizador-PC"

# Inicializar git
git init
git add .
git commit -m "feat: initial release v2.0.0"

# Conectar y subir
git branch -M main
git remote add origin https://github.com/TU_USUARIO/Optimizador-PC.git
git push -u origin main
```

> **⚠️ Cambia `TU_USUARIO` por tu usuario real de GitHub**

---

## 3️⃣ Editar install.ps1 con tu Usuario (30 seg)

Abre `install.ps1` y cambia la línea **37**:
```powershell
[string]$GitHubRepo = "TU_USUARIO/Optimizador-PC",
```
Por:
```powershell
[string]$GitHubRepo = "TU_USUARIO_REAL/Optimizador-PC",
```

Commit y push:
```bash
git add install.ps1
git commit -m "chore: update install.ps1 repo reference"
git push
```

---

## 4️⃣ Crear Primer Release (Compila .exe automático) (3-5 min)

### Opción A: Git Tag (Automático)
```bash
git tag v2.0.0
git push origin v2.0.0
```

### Opción B: GitHub Actions Manual
1. Ve a tu repo en GitHub
2. Pestaña **Actions** → **Build & Release**
3. **Run workflow** → Version: `v2.0.0` → **Run workflow**

Esto:
- ✅ Compila el `.exe` standalone con PyInstaller
- ✅ Crea `OptimizadorPC_Portable.zip`
- ✅ Publica Release en GitHub con los assets
- ✅ Actualiza `install.ps1` automáticamente

---

## 5️⃣ Probar Instalación (1 min)

En **PowerShell COMO ADMINISTRADOR**:
```powershell
# Instalador one-liner (estilo debloat)
irm https://raw.githubusercontent.com/TU_USUARIO/Optimizador-PC/main/install.ps1 | iex
```

### Opciones del instalador:
```powershell
# Instalar y ejecutar directo
irm https://raw.githubusercontent.com/TU_USUARIO/Optimizador-PC/main/install.ps1 | iex -RunAfterInstall

# Solo descargar portable (sin instalar)
irm https://raw.githubusercontent.com/TU_USUARIO/Optimizador-PC/main/install.ps1 | iex -NoShortcut -NoPath

# Desinstalar
irm https://raw.githubusercontent.com/TU_USUARIO/Optimizador-PC/main/install.ps1 | iex -Uninstall
```

---

## 6️⃣ Verificar que Funciona

Tras instalar, deberías ver:
```
✅ Instalado correctamente en: C:\Users\TuUsuario\AppData\Local\OptimizadorPC\OptimizadorPC.exe
🔗 Acceso directo creado en Escritorio
📂 Añadido al PATH de usuario
```

Ahora puedes ejecutar:
- **Desde Escritorio**: Doble clic en "Optimizador PC Universal"
- **Desde terminal**: `OptimizadorPC` (nueva ventana PowerShell)
- **Directo**: `%LOCALAPPDATA%\OptimizadorPC\OptimizadorPC.exe`

---

## 🔧 Build Local (Para probar antes de push)

Si tienes Python instalado localmente:
```powershell
# Compilar .exe
.\build_local.ps1

# Compilar + crear portable ZIP
.\build_local.ps1 -Portable

# Limpiar y recompilar
.\build_local.ps1 -Clean -Portable
```

---

## 📋 Checklist Final

- [ ] Repositorio creado en GitHub
- [ ] Código subido a `main`
- [ ] `install.ps1` actualizado con tu usuario
- [ ] Tag `v2.0.0` pusheado (o workflow ejecutado)
- [ ] Release visible en GitHub con `OptimizadorPC.exe` y `OptimizadorPC_Portable.zip`
- [ ] Instalador one-liner probado y funcionando
- [ ] README.md actualizado con tu usuario en las URLs

---

## 🎉 ¡Listo!

Tu optimizador ya se puede instalar en cualquier PC con:
```powershell
irm https://raw.githubusercontent.com/TU_USUARIO/Optimizador-PC/main/install.ps1 | iex
```

**Sin Python, sin dependencias, un solo comando.** 🚀