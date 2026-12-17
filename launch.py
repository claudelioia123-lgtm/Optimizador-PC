#!/usr/bin/env python3
"""
Launch script for Optimizador PC Universal
Checks for admin rights and launches the application
"""

import sys
import os
import platform
import ctypes

def is_admin():
    """Check if running as administrator"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    """Re-run the script as administrator"""
    if platform.system() == "Windows":
        script = os.path.abspath(__file__)
        params = ' '.join([f'"{arg}"' for arg in sys.argv[1:]])
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, f'"{script}" {params}', None, 1)
        sys.exit(0)

def main():
    # Add src to path
    src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
    sys.path.insert(0, src_path)

    # Check for admin
    if not is_admin():
        print("⚠️  No se detectaron permisos de administrador")
        print("   Algunas optimizaciones requerirán permisos elevados")
        print()
        response = input("¿Desea relanzar como administrador? (s/n): ").strip().lower()
        if response in ('s', 'si', 'sí', 'y', 'yes'):
            run_as_admin()
        else:
            print("Continuando sin permisos de administrador...")
            print("   Nota: Algunas funciones estarán limitadas")
            print()

    # Import and run main
    from main import main as app_main
    app_main()

if __name__ == "__main__":
    main()