#!/usr/bin/env python3
"""
Verification script - Run after Python installation to verify everything works
"""

import sys
import os
import subprocess

def check_python_version():
    """Check Python version meets requirements"""
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ required")
        return False
    print("✅ Python version OK")
    return True

def check_modules():
    """Check required standard library modules"""
    required = [
        'tkinter', 'subprocess', 'json', 'platform', 'threading',
        'datetime', 'os', 'sys', 'ctypes', 'winreg', 're', 'filedialog'
    ]

    missing = []
    for mod in required:
        try:
            __import__(mod)
            print(f"✅ {mod}")
        except ImportError:
            print(f"❌ {mod} - MISSING")
            missing.append(mod)

    if missing:
        print(f"\nMissing modules: {missing}")
        print("tkinter may need: sudo apt-get install python3-tk (Linux)")
        return False
    return True

def check_project_structure():
    """Verify project files exist"""
    base = os.path.dirname(os.path.abspath(__file__))
    required_files = [
        'src/__init__.py',
        'src/main.py',
        'src/hardware_detector.py',
        'src/optimization_engine.py',
        'src/tweak_executor.py',
        'src/gui.py',
        'launch.py',
        'OptimizadorPC.bat',
        'OptimizadorPC.ps1',
        'README.md'
    ]

    missing = []
    for f in required_files:
        path = os.path.join(base, f)
        if os.path.exists(path):
            print(f"✅ {f}")
        else:
            print(f"❌ {f} - MISSING")
            missing.append(f)

    return len(missing) == 0

def check_admin():
    """Check if running as admin"""
    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
        if is_admin:
            print("🛡️  Running as ADMINISTRATOR")
        else:
            print("⚠️  Running as standard user (some features limited)")
        return True
    except:
        print("❓ Could not determine admin status")
        return False

def test_hardware_detection():
    """Test hardware detection"""
    print("\n🔍 Testing hardware detection...")
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

    try:
        from hardware_detector import HardwareDetector
        detector = HardwareDetector()
        info = detector.detect_all()

        print(f"  CPU: {info['cpu'].get('name', 'N/A')}")
        print(f"  RAM: {info['ram'].get('total_gb', 0)} GB")
        print(f"  GPU(s): {len(info.get('gpu', []))} detected")
        for gpu in info.get('gpu', []):
            print(f"    - {gpu.get('name', 'Unknown')}")
        print(f"  Storage: {len(info.get('storage', []))} drives")
        print(f"  Type: {'Laptop' if info.get('is_laptop') else 'Desktop'}")
        print("✅ Hardware detection working")
        return True
    except Exception as e:
        print(f"❌ Hardware detection failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_optimization_engine():
    """Test optimization engine"""
    print("\n🧠 Testing optimization engine...")
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

    try:
        from optimization_engine import OptimizationEngine

        # Fake hardware for testing
        fake_hw = {
            "is_laptop": True,
            "cpu": {"name": "Intel Core i5-7200U", "vendor": "Intel", "cores": 2, "threads": 4, "clock_mhz": 2500},
            "gpu": [{"name": "Intel HD Graphics 620"}],
            "ram": {"total_gb": 8.0, "speed_mhz": 2133},
            "storage": [{"model": "Samsung SSD", "size": "256GB", "mediatype": "SSD"}]
        }

        engine = OptimizationEngine(fake_hw)
        result = engine.analyze()

        print(f"  Recommendations: {len(result['recommendations'])}")
        print(f"  Auto tweaks: {len(result['auto_tweaks'])}")

        for r in result['recommendations'][:3]:
            print(f"    - [{r['category']}] {r['title']}")

        print("✅ Optimization engine working")
        return True
    except Exception as e:
        print(f"❌ Optimization engine failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_tweak_executor():
    """Test tweak executor (dry run)"""
    print("\n⚙️  Testing tweak executor...")
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

    try:
        from tweak_executor import TweakExecutor
        executor = TweakExecutor()

        fake_hw = {
            "is_laptop": True,
            "cpu": {"name": "Intel Core i5-7200U", "vendor": "Intel"},
            "gpu": [{"name": "Intel HD Graphics 620"}],
            "ram": {"total_gb": 8.0},
            "storage": [{"model": "Samsung SSD", "mediatype": "SSD"}]
        }

        tweaks = executor.get_available_tweaks(fake_hw)
        print(f"  Available tweaks for this hardware: {len(tweaks)}")

        for t in tweaks:
            print(f"    - [{t['category']}] {t['name']}")

        print("✅ Tweak executor working")
        return True
    except Exception as e:
        print(f"❌ Tweak executor failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("=" * 60)
    print("  OPTIMIZADOR PC UNIVERSAL - VERIFICACIÓN DE INSTALACIÓN")
    print("=" * 60)

    all_ok = True

    print("\n1. VERSIÓN DE PYTHON")
    all_ok &= check_python_version()

    print("\n2. MÓDULOS REQUERIDOS")
    all_ok &= check_modules()

    print("\n3. ESTRUCTURA DEL PROYECTO")
    all_ok &= check_project_structure()

    print("\n4. PERMISOS DE ADMINISTRADOR")
    check_admin()

    print("\n5. DETECCIÓN DE HARDWARE")
    all_ok &= test_hardware_detection()

    print("\n6. MOTOR DE OPTIMIZACIÓN")
    all_ok &= test_optimization_engine()

    print("\n7. EJECUTOR DE AJUSTES")
    all_ok &= test_tweak_executor()

    print("\n" + "=" * 60)
    if all_ok:
        print("  ✅ TODO CORRECTO - La aplicación está lista para usar")
        print("  Ejecuta: python launch.py")
        print("  O doble clic en: OptimizadorPC.bat")
    else:
        print("  ❌ HAY PROBLEMAS - Revisa los errores arriba")
    print("=" * 60)

    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())