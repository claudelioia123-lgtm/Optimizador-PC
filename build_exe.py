#!/usr/bin/env python3
"""
Build script to create standalone .exe using PyInstaller
Run after installing PyInstaller: pip install pyinstaller
"""

import os
import sys
import subprocess
import shutil

def build_exe():
    """Build standalone executable"""

    project_dir = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.join(project_dir, 'src')

    # PyInstaller command
    cmd = [
        'pyinstaller',
        '--name=OptimizadorPC',
        '--onefile',              # Single executable
        '--windowed',             # No console window (GUI app)
        '--icon=NONE',            # Add custom icon later if needed
        '--add-data=src;src',     # Include src folder
        '--clean',                # Clean cache
        '--noconfirm',            # Overwrite without asking
        os.path.join(src_dir, 'main.py')
    ]

    print("🔨 Building executable with PyInstaller...")
    print(f"Command: {' '.join(cmd)}")

    try:
        result = subprocess.run(cmd, cwd=project_dir, capture_output=True, text=True, timeout=300)

        if result.returncode == 0:
            print("✅ Build successful!")
            exe_path = os.path.join(project_dir, 'dist', 'OptimizadorPC.exe')
            if os.path.exists(exe_path):
                size_mb = os.path.getsize(exe_path) / (1024*1024)
                print(f"📦 Executable: {exe_path} ({size_mb:.1f} MB)")
            return True
        else:
            print("❌ Build failed:")
            print(result.stdout)
            print(result.stderr)
            return False

    except subprocess.TimeoutExpired:
        print("❌ Build timed out")
        return False
    except FileNotFoundError:
        print("❌ PyInstaller not found. Install with: pip install pyinstaller")
        return False
    except Exception as e:
        print(f"❌ Build error: {e}")
        return False

def create_portable_version():
    """Create portable folder version (not single exe)"""

    project_dir = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.join(project_dir, 'src')
    portable_dir = os.path.join(project_dir, 'OptimizadorPC_Portable')

    print("📁 Creating portable version...")

    # Clean previous
    if os.path.exists(portable_dir):
        shutil.rmtree(portable_dir)

    os.makedirs(portable_dir)

    # Copy source files
    shutil.copytree(src_dir, os.path.join(portable_dir, 'src'))

    # Copy launchers
    for f in ['launch.py', 'OptimizadorPC.bat', 'OptimizadorPC.ps1', 'README.md']:
        src = os.path.join(project_dir, f)
        if os.path.exists(src):
            shutil.copy2(src, portable_dir)

    # Create run.bat for portable
    run_bat = os.path.join(portable_dir, 'RUN_OPTIMIZER.bat')
    with open(run_bat, 'w') as f:
        f.write('''@echo off
chcp 65001 >nul
title Optimizador PC Universal - Portable
python launch.py
pause
''')

    print(f"✅ Portable version created at: {portable_dir}")
    return True

if __name__ == "__main__":
    print("=" * 50)
    print("  BUILD SCRIPT - OPTIMIZADOR PC UNIVERSAL")
    print("=" * 50)

    if len(sys.argv) > 1 and sys.argv[1] == 'portable':
        create_portable_version()
    else:
        build_exe()