"""
Motor de Reglas de Optimización Universal
Genera recomendaciones y ajustes óptimos basados en el hardware detectado
"""

class OptimizationEngine:
    def __init__(self, hardware_info):
        self.hw = hardware_info
        self.recommendations = []
        self.auto_tweaks = []

    def analyze(self):
        self._analyze_power_plan()
        self._analyze_gpu()
        self._analyze_ram()
        self._analyze_windows_services()
        self._analyze_overclock_safety()
        return {
            "recommendations": self.recommendations,
            "auto_tweaks": self.auto_tweaks
        }

    def _analyze_power_plan(self):
        is_laptop = self.hw.get("is_laptop", False)
        if is_laptop:
            self.recommendations.append({
                "category": "Energía",
                "title": "Plan de Alto Rendimiento Guiado",
                "desc": "En laptops, activa 'Alto Rendimiento' solo cuando estés conectado al cargador para evitar sobrecalentamiento y desgaste rápido de batería.",
                "safe_for_auto": False
            })
            self.auto_tweaks.append({
                "id": "power_high_perf",
                "title": "Activar Modo de Máximo Rendimiento",
                "action": "set_power_plan_high"
            })
        else:
            self.auto_tweaks.append({
                "id": "power_ultimate_perf",
                "title": "Activar Plan Ultimate Performance (Desktop)",
                "action": "set_power_plan_ultimate"
            })

    def _analyze_gpu(self):
        gpus = self.hw.get("gpu", [])
        for gpu in gpus:
            name = gpu.get("name", "").lower()
            if "nvidia" in name:
                self.recommendations.append({
                    "category": "Gráficos",
                    "title": "Optimización Control Panel NVIDIA",
                    "desc": "Configurar 'Modo de control de energía' en 'Preferir rendimiento máximo' y 'Filtrado de texturas' en 'Rendimiento'.",
                    "safe_for_auto": True
                })
            elif "amd" in name or "radeon" in name:
                self.recommendations.append({
                    "category": "Gráficos",
                    "title": "Ajustes AMD Software",
                    "desc": "Activar Radeon Anti-Lag y ajustar perfil de energía GPU a Rendimiento.",
                    "safe_for_auto": True
                })
            elif "intel" in name:
                self.recommendations.append({
                    "category": "Gráficos",
                    "title": "Optimizaciones GPU Integrada Intel",
                    "desc": "Ajustar memoria compartida en BIOS si es posible, desactivar conservación de batería en Centro de Comando Intel.",
                    "safe_for_auto": False
                })

    def _analyze_ram(self):
        ram_gb = self.hw.get("ram", {}).get("total_gb", 0)
        if ram_gb <= 8:
            self.auto_tweaks.append({
                "id": "optimize_paging_file",
                "title": "Optimizar Archivo de Paginación (Memoria Virtual)",
                "action": "set_custom_pagefile"
            })
            self.recommendations.append({
                "category": "RAM",
                "title": "Cierre de Procesos en Segundo Plano",
                "desc": "Tienes 8GB o menos de RAM. Se recomienda cerrar navegadores pesados y apps como Discord/Spotify durante juegos.",
                "safe_for_auto": False
            })

    def _analyze_windows_services(self):
        self.auto_tweaks.extend([
            {
                "id": "disable_telemetry",
                "title": "Desactivar Telemetría y Rastreo de Windows",
                "action": "disable_telemetry_services"
            },
            {
                "id": "disable_game_bar",
                "title": "Optimizar Xbox Game Bar y Modo Juego",
                "action": "optimize_game_mode"
            },
            {
                "id": "clear_temp_files",
                "title": "Limpiar Archivos Temporales y Caché del Sistema",
                "action": "clear_temp"
            }
        ])

    def _analyze_overclock_safety(self):
        is_laptop = self.hw.get("is_laptop", False)
        cpu = self.hw.get("cpu", {})

        if is_laptop:
            self.recommendations.append({
                "category": "Overclocking",
                "title": "Advertencia de Overclock en Laptop (Undervolting Recomendado)",
                "desc": "En computadoras portátiles NO se recomienda aumentar frecuencias (overclock) por limitaciones térmicas. En su lugar, se sugiere Undervolting (reducir voltaje) usando ThrottleStop o Ryzen Controller para bajar temperaturas hasta 10°C-15°C sin perder rendimiento.",
                "safe_for_auto": False
            })
        else:
            self.recommendations.append({
                "category": "Overclocking",
                "title": "Guía de Overclocking Seguro para Desktop",
                "desc": "Tu equipo de escritorio permite overclock seguro en GPU (usando MSI Afterburner) y en CPU desde BIOS (XMP/DOCP para la RAM).",
                "safe_for_auto": False
            })

if __name__ == "__main__":
    fake_hw = {
        "is_laptop": True,
        "cpu": {"name": "Intel Core i5-7200U", "vendor": "Intel"},
        "gpu": [{"name": "Intel HD Graphics 620"}],
        "ram": {"total_gb": 8.0}
    }
    engine = OptimizationEngine(fake_hw)
    res = engine.analyze()
    print("Recomendaciones Guiadas:")
    for r in res["recommendations"]:
        print(f" - [{r['category']}] {r['title']}: {r['desc']}\n")
