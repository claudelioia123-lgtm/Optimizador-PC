#!/usr/bin/env python3
"""
Optimizador PC Universal - Main Entry Point
Universal PC Optimizer for Laptops and Desktops
Detects hardware and provides guided/automatic optimization
"""

import sys
import os
import json
import threading
import subprocess
import platform
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from hardware_detector import HardwareDetector
from optimization_engine import OptimizationEngine
from tweak_executor import TweakExecutor
from gui import OptimizerGUI


class UniversalOptimizer:
    def __init__(self):
        self.hardware_info = None
        self.optimization_plan = None
        self.executor = TweakExecutor()
        self.log_callback = None

    def set_log_callback(self, callback):
        self.log_callback = callback
        self.executor.set_log_callback(callback)

    def log(self, message):
        if self.log_callback:
            self.log_callback(message)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")

    def detect_hardware(self):
        """Detect all hardware components"""
        self.log("🔍 Detectando hardware...")
        detector = HardwareDetector()
        self.hardware_info = detector.detect_all()
        self.log(f"✅ Hardware detectado: {self.hardware_info['cpu'].get('name', 'Desconocido')}")
        self.log(f"   RAM: {self.hardware_info['ram'].get('total_gb', 0)} GB")
        self.log(f"   GPU: {', '.join([g.get('name', '') for g in self.hardware_info.get('gpu', [])])}")
        self.log(f"   Tipo: {'Laptop' if self.hardware_info.get('is_laptop') else 'Desktop'}")
        return self.hardware_info

    def analyze_optimizations(self):
        """Generate optimization plan based on hardware"""
        if not self.hardware_info:
            self.detect_hardware()

        self.log("🧠 Analizando optimizaciones óptimas...")
        engine = OptimizationEngine(self.hardware_info)
        self.optimization_plan = engine.analyze()

        rec_count = len(self.optimization_plan['recommendations'])
        auto_count = len(self.optimization_plan['auto_tweaks'])
        self.log(f"✅ Plan generado: {rec_count} recomendaciones guiadas, {auto_count} ajustes automáticos")
        return self.optimization_plan

    def run_auto_mode(self, selected_tweaks=None):
        """Run automatic optimization mode"""
        if not self.optimization_plan:
            self.analyze_optimizations()

        tweaks_to_run = selected_tweaks or self.optimization_plan['auto_tweaks']
        self.log(f"🚀 Iniciando modo automático: {len(tweaks_to_run)} ajustes")

        results = []
        for tweak in tweaks_to_run:
            self.log(f"⚙️  Aplicando: {tweak['title']}")
            try:
                result = self.executor.execute(tweak['action'], self.hardware_info)
                results.append({
                    'tweak': tweak,
                    'success': result.get('success', False),
                    'message': result.get('message', ''),
                    'requires_reboot': result.get('requires_reboot', False)
                })
                if result.get('success'):
                    self.log(f"   ✅ {tweak['title']}: {result.get('message', 'Completado')}")
                else:
                    self.log(f"   ❌ {tweak['title']}: {result.get('message', 'Error')}")
            except Exception as e:
                self.log(f"   ❌ {tweak['title']}: Error - {str(e)}")
                results.append({
                    'tweak': tweak,
                    'success': False,
                    'message': str(e),
                    'requires_reboot': False
                })

        # Summary
        successful = sum(1 for r in results if r['success'])
        self.log(f"🏁 Modo automático completado: {successful}/{len(results)} exitosos")

        requires_reboot = any(r['requires_reboot'] for r in results)
        if requires_reboot:
            self.log("⚠️  Se requiere reinicio para aplicar algunos cambios")

        return results

    def get_guided_steps(self):
        """Get step-by-step guided optimization instructions"""
        if not self.optimization_plan:
            self.analyze_optimizations()

        steps = []
        for i, rec in enumerate(self.optimization_plan['recommendations'], 1):
            steps.append({
                'step': i,
                'category': rec['category'],
                'title': rec['title'],
                'description': rec['desc'],
                'safe_for_auto': rec.get('safe_for_auto', False)
            })
        return steps

    def export_report(self, filepath):
        """Export optimization report as JSON"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'hardware': self.hardware_info,
            'optimization_plan': self.optimization_plan,
            'system_info': {
                'os': platform.platform(),
                'python_version': platform.python_version()
            }
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        self.log(f"📄 Reporte exportado a: {filepath}")


def main():
    """Main entry point - launches GUI"""
    import argparse

    parser = argparse.ArgumentParser(description='Optimizador PC Universal v2.0')
    parser.add_argument('--version', action='version', version='%(prog)s 2.0.0')
    parser.add_argument('--help', '-h', action='help', help='Mostrar esta ayuda')
    parser.add_argument('--cli', action='store_true', help='Ejecutar en modo CLI (sin GUI)')
    parser.add_argument('--auto', action='store_true', help='Ejecutar optimización automática completa')
    parser.add_argument('--detect-only', action='store_true', help='Solo detectar hardware y salir')
    parser.add_argument('--export-report', metavar='FILE', help='Exportar reporte JSON a archivo')

    args = parser.parse_args()

    # Check for admin rights on Windows
    if platform.system() == "Windows":
        try:
            import ctypes
            is_admin = ctypes.windll.shell32.IsUserAnAdmin()
            if not is_admin:
                print("⚠️  Para funcionalidad completa, ejecuta como Administrador")
        except:
            pass

    optimizer = UniversalOptimizer()
    optimizer.set_log_callback(lambda msg: print(msg))

    # CLI modes
    if args.detect_only:
        hw = optimizer.detect_hardware()
        import json
        print(json.dumps(hw, indent=2, ensure_ascii=False))
        return 0

    if args.cli or args.auto:
        optimizer.detect_hardware()
        optimizer.analyze_optimizations()

        if args.export_report:
            optimizer.export_report(args.export_report)

        if args.auto:
            print("\n🚀 Ejecutando optimización automática completa...")
            results = optimizer.run_auto_mode()
            successful = sum(1 for r in results if r['success'])
            print(f"\n🏁 Completado: {successful}/{len(results)} exitosos")
            if any(r.get('requires_reboot') for r in results):
                print("⚠️  Se requiere reinicio")
            return 0 if successful == len(results) else 1

        # CLI interactive mode
        print("\n📖 Modo GUI desactivado. Usa --auto para optimización automática.")
        return 0

    # Default: GUI mode
    app = OptimizerGUI()
    app.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())