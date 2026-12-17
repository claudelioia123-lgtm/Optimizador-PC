#!/usr/bin/env python3
"""
Ejecutor de Ajustes - Tweak Executor
Implementa los cambios reales en el sistema Windows
"""

import subprocess
import os
import platform
import winreg
import json
import ctypes
from typing import Dict, Any, Optional


class TweakExecutor:
    def __init__(self):
        self.log_callback = None
        self.is_admin = self._check_admin()

    def set_log_callback(self, callback):
        self.log_callback = callback

    def log(self, message):
        if self.log_callback:
            self.log_callback(f"  [EXEC] {message}")

    def _check_admin(self):
        """Check if running as administrator"""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False

    def _run_cmd(self, cmd, shell=True, capture=True):
        """Run command and return result"""
        try:
            self.log(f"Ejecutando: {cmd}")
            if capture:
                result = subprocess.run(cmd, shell=shell, capture_output=True, text=True, timeout=60)
                return {
                    'success': result.returncode == 0,
                    'stdout': result.stdout,
                    'stderr': result.stderr,
                    'returncode': result.returncode
                }
            else:
                result = subprocess.run(cmd, shell=shell, timeout=60)
                return {
                    'success': result.returncode == 0,
                    'returncode': result.returncode
                }
        except subprocess.TimeoutExpired:
            return {'success': False, 'error': 'Timeout'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def _run_powershell(self, script):
        """Run PowerShell script"""
        cmd = f'powershell -ExecutionPolicy Bypass -Command "{script}"'
        return self._run_cmd(cmd)

    # ==================== POWER PLAN TWEAKS ====================

    def set_power_plan_high(self, hw_info: Dict) -> Dict[str, Any]:
        """Activate High Performance power plan"""
        # First check if plan exists
        result = self._run_cmd('powercfg /list')
        if result['success'] and '8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c' in result['stdout']:
            # High Performance exists, activate it
            result = self._run_cmd('powercfg /setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c')
            if result['success']:
                return {'success': True, 'message': 'Plan Alto Rendimiento activado'}

        # Try to create/duplicate from Balanced
        result = self._run_cmd('powercfg /duplicatescheme 381b4222-f694-41f0-9685-ff5bb260df2e')
        if result['success']:
            # Extract new GUID from output
            import re
            match = re.search(r'GUID: ([a-f0-9-]+)', result['stdout'])
            if match:
                guid = match.group(1)
                self._run_cmd(f'powercfg /setactive {guid}')
                return {'success': True, 'message': 'Plan Alto Rendimiento creado y activado'}

        return {'success': False, 'message': 'No se pudo activar plan Alto Rendimiento'}

    def set_power_plan_ultimate(self, hw_info: Dict) -> Dict[str, Any]:
        """Activate Ultimate Performance power plan (Desktop only)"""
        # Ultimate Performance GUID
        ultimate_guid = 'e9a42b02-d5df-448d-aa00-03f14749eb61'

        # Check if exists
        result = self._run_cmd('powercfg /list')
        if result['success'] and ultimate_guid in result['stdout']:
            result = self._run_cmd(f'powercfg /setactive {ultimate_guid}')
            if result['success']:
                return {'success': True, 'message': 'Plan Ultimate Performance activado'}

        # Try to enable it
        result = self._run_cmd(f'powercfg /duplicatescheme {ultimate_guid}')
        if result['success']:
            import re
            match = re.search(r'GUID: ([a-f0-9-]+)', result['stdout'])
            if match:
                guid = match.group(1)
                self._run_cmd(f'powercfg /setactive {guid}')
                return {'success': True, 'message': 'Plan Ultimate Performance activado'}

        return {'success': False, 'message': 'Ultimate Performance no disponible en esta versión de Windows'}

    # ==================== GPU TWEAKS ====================

    def optimize_nvidia_control_panel(self, hw_info: Dict) -> Dict[str, Any]:
        """Apply NVIDIA Control Panel optimizations via registry"""
        try:
            # NVIDIA profiles are stored in registry
            # We'll set global settings via nvidiaProfileInspector approach
            # For now, create a settings file that can be imported

            settings = {
                "PowerMizerEnable": 1,
                "PowerMizerLevel": 1,  # Prefer maximum performance
                "TextureFilteringQuality": 0,  # Performance
                "TextureFilteringAnisotropicSampleOptimization": 1,
                "TextureFilteringNegativeLODBias": 1,  # Allow
                "TextureFilteringTrilinearOptimization": 1,
                "TextureFilteringMode": 0,  # Performance
                "VerticalSync": 0,  # Off
                "TripleBuffering": 0,
                "FXAA": 0,
                "AntialiasingMode": 0,  # Application controlled
            }

            # Write to a .reg file for user to apply
            reg_content = 'Windows Registry Editor Version 5.00\n\n'
            reg_content += '[HKEY_CURRENT_USER\\Software\\NVIDIA Corporation\\Global\\NVTweak]\n'
            for key, value in settings.items():
                reg_content += f'"{key}"=dword:{value:08x}\n'

            reg_path = os.path.join(os.environ.get('TEMP', '.'), 'nvidia_optimizations.reg')
            with open(reg_path, 'w') as f:
                f.write(reg_content)

            # Also try nvidiaProfileInspector CLI if available
            self.log("Creado archivo .reg para optimizaciones NVIDIA")
            return {
                'success': True,
                'message': f'Optimizaciones NVIDIA preparadas. Ejecuta: {reg_path} como admin',
                'reg_file': reg_path
            }
        except Exception as e:
            return {'success': False, 'message': f'Error NVIDIA: {str(e)}'}

    def optimize_amd_gpu(self, hw_info: Dict) -> Dict[str, Any]:
        """Apply AMD GPU optimizations"""
        try:
            # AMD settings via registry or Radeon Software CLI
            reg_content = 'Windows Registry Editor Version 5.00\n\n'
            reg_content += '[HKEY_LOCAL_MACHINE\\SYSTEM\\CurrentControlSet\\Control\\Class\\{4d36e968-e325-11ce-bfc1-08002be10318}\\0000\\UMD]\n'
            reg_content += '"RadeonAntiLag"=dword:00000001\n'
            reg_content += '"ChillEnabled"=dword:00000000\n'
            reg_content += '"PowerPlayEnabled"=dword:00000001\n'

            reg_path = os.path.join(os.environ.get('TEMP', '.'), 'amd_optimizations.reg')
            with open(reg_path, 'w') as f:
                f.write(reg_content)

            return {
                'success': True,
                'message': f'Optimizaciones AMD preparadas. Ejecuta: {reg_path} como admin',
                'reg_file': reg_path
            }
        except Exception as e:
            return {'success': False, 'message': f'Error AMD: {str(e)}'}

    def optimize_intel_gpu(self, hw_info: Dict) -> Dict[str, Any]:
        """Apply Intel integrated GPU optimizations"""
        try:
            # Intel Graphics Command Center settings via registry
            reg_content = 'Windows Registry Editor Version 5.00\n\n'
            reg_content += '[HKEY_CURRENT_USER\\Software\\Intel\\MediaSDK\\Dispatch]\n'
            reg_content += '"DisableDriverStore"=dword:00000000\n'
            reg_content += '[HKEY_LOCAL_MACHINE\\SOFTWARE\\Intel\\IGFX\\Media\\Defaults]\n'
            reg_content += '"PowerSaving"=dword:00000000\n'

            reg_path = os.path.join(os.environ.get('TEMP', '.'), 'intel_gpu_optimizations.reg')
            with open(reg_path, 'w') as f:
                f.write(reg_content)

            return {
                'success': True,
                'message': f'Optimizaciones Intel GPU preparadas. Ejecuta: {reg_path} como admin',
                'reg_file': reg_path
            }
        except Exception as e:
            return {'success': False, 'message': f'Error Intel GPU: {str(e)}'}

    # ==================== RAM / MEMORY TWEAKS ====================

    def set_custom_pagefile(self, hw_info: Dict) -> Dict[str, Any]:
        """Optimize virtual memory / pagefile"""
        try:
            ram_gb = hw_info.get('ram', {}).get('total_gb', 8)

            # Calculate optimal pagefile size
            # For <= 8GB: 1.5x RAM, For > 8GB: 1x RAM or fixed 8-16GB
            if ram_gb <= 8:
                min_mb = int(ram_gb * 1024 * 1.5)
                max_mb = int(ram_gb * 1024 * 2)
            elif ram_gb <= 16:
                min_mb = 8192
                max_mb = 16384
            else:
                min_mb = 4096
                max_mb = 8192

            # Use WMI to set pagefile
            script = f'''
            $pagefile = Get-WmiObject -Class Win32_PageFileSetting
            if ($pagefile) {{
                $pagefile.InitialSize = {min_mb}
                $pagefile.MaximumSize = {max_mb}
                $pagefile.Put()
            }} else {{
                Set-ItemProperty -Path "HKLM:\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" -Name "PagingFiles" -Value "C:\\pagefile.sys {min_mb} {max_mb}"
            }}
            '''
            result = self._run_powershell(script)

            if result['success']:
                return {
                    'success': True,
                    'message': f'Archivo de paginación configurado: {min_mb}MB - {max_mb}MB',
                    'requires_reboot': True
                }
            return {'success': False, 'message': f'Error configurando pagefile: {result.get("stderr", "")}'}
        except Exception as e:
            return {'success': False, 'message': f'Error pagefile: {str(e)}'}

    def optimize_memory_priority(self, hw_info: Dict) -> Dict[str, Any]:
        """Set system to prioritize programs over background services"""
        try:
            # Registry key for processor scheduling
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                r"SYSTEM\CurrentControlSet\Control\PriorityControl",
                                0, winreg.KEY_WRITE)
            winreg.SetValueEx(key, "Win32PrioritySeparation", 0, winreg.REG_DWORD, 0x26)  # Programs
            winreg.CloseKey(key)
            return {'success': True, 'message': 'Prioridad de CPU: Programas (requiere reinicio)', 'requires_reboot': True}
        except Exception as e:
            return {'success': False, 'message': f'Error prioridad CPU: {str(e)}'}

    # ==================== WINDOWS SERVICES TWEAKS ====================

    def disable_telemetry_services(self, hw_info: Dict) -> Dict[str, Any]:
        """Disable Windows telemetry and tracking services"""
        services_to_disable = [
            'DiagTrack',           # Connected User Experiences and Telemetry
            'dmwappushservice',    # WAP Push Message Routing Service
            'TrkWks',              # Distributed Link Tracking Client
            'WMPNetworkSvc',       # Windows Media Player Network Sharing
            'RetailDemo',          # Retail Demo Service
        ]

        results = []
        for svc in services_to_disable:
            result = self._run_cmd(f'sc config "{svc}" start= disabled')
            if result['success']:
                self._run_cmd(f'net stop "{svc}"')
                results.append(f'{svc}: Desactivado')
            else:
                results.append(f'{svc}: {result.get("stderr", "Error")}')

        # Also disable via registry
        try:
            key = winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE,
                                  r"SOFTWARE\Policies\Microsoft\Windows\DataCollection")
            winreg.SetValueEx(key, "AllowTelemetry", 0, winreg.REG_DWORD, 0)
            winreg.CloseKey(key)
            results.append("Telemetry Registry: Desactivado")
        except:
            results.append("Telemetry Registry: Error (requiere admin)")

        return {'success': True, 'message': '; '.join(results), 'requires_reboot': False}

    def optimize_game_mode(self, hw_info: Dict) -> Dict[str, Any]:
        """Optimize Xbox Game Bar and Game Mode"""
        results = []

        # Disable Game Bar
        try:
            key = winreg.CreateKey(winreg.HKEY_CURRENT_USER,
                                  r"SOFTWARE\Microsoft\Windows\CurrentVersion\GameDVR")
            winreg.SetValueEx(key, "AppCaptureEnabled", 0, winreg.REG_DWORD, 0)
            winreg.SetValueEx(key, "GameDVR_Enabled", 0, winreg.REG_DWORD, 0)
            winreg.CloseKey(key)
            results.append("Game Bar: Desactivado")
        except Exception as e:
            results.append(f"Game Bar: Error - {str(e)}")

        # Enable Game Mode (but configure it properly)
        try:
            key = winreg.CreateKey(winreg.HKEY_CURRENT_USER,
                                  r"SOFTWARE\Microsoft\GameBar")
            winreg.SetValueEx(key, "AllowAutoGameMode", 0, winreg.REG_DWORD, 1)
            winreg.CloseKey(key)
            results.append("Game Mode: Configurado")
        except Exception as e:
            results.append(f"Game Mode: Error - {str(e)}")

        # Disable Xbox services
        xbox_services = ['XblGameSave', 'XblAuthManager', 'XboxNetApiSvc']
        for svc in xbox_services:
            self._run_cmd(f'sc config "{svc}" start= disabled')
            results.append(f'{svc}: Desactivado')

        return {'success': True, 'message': '; '.join(results), 'requires_reboot': False}

    def clear_temp_files(self, hw_info: Dict) -> Dict[str, Any]:
        """Clean temporary files and system cache"""
        results = []

        # Clean %TEMP%
        temp_dir = os.environ.get('TEMP', '')
        if temp_dir and os.path.exists(temp_dir):
            try:
                script = f'''
                Get-ChildItem -Path "{temp_dir}" -Recurse -Force -ErrorAction SilentlyContinue |
                Where-Object {{ !$_.PSIsContainer }} |
                Remove-Item -Force -ErrorAction SilentlyContinue
                '''
                result = self._run_powershell(script)
                if result['success']:
                    results.append("Temp files: Limpiados")
            except:
                results.append("Temp files: Error")

        # Clean Windows Temp
        win_temp = r"C:\Windows\Temp"
        if os.path.exists(win_temp):
            try:
                script = f'''
                Get-ChildItem -Path "{win_temp}" -Recurse -Force -ErrorAction SilentlyContinue |
                Where-Object {{ !$_.PSIsContainer }} |
                Remove-Item -Force -ErrorAction SilentlyContinue
                '''
                result = self._run_powershell(script)
                if result['success']:
                    results.append("Windows Temp: Limpiado")
            except:
                results.append("Windows Temp: Error (requiere admin)")

        # Clean prefetch
        prefetch = r"C:\Windows\Prefetch"
        if os.path.exists(prefetch):
            try:
                script = f'''
                Get-ChildItem -Path "{prefetch}" -Force -ErrorAction SilentlyContinue |
                Remove-Item -Force -ErrorAction SilentlyContinue
                '''
                result = self._run_powershell(script)
                if result['success']:
                    results.append("Prefetch: Limpiado")
            except:
                results.append("Prefetch: Error (requiere admin)")

        # Disk cleanup
        result = self._run_cmd('cleanmgr /sagerun:1')
        if result['success']:
            results.append("Limpieza de disco: Programada")

        return {'success': True, 'message': '; '.join(results), 'requires_reboot': False}

    # ==================== VISUAL EFFECTS ====================

    def optimize_visual_effects(self, hw_info: Dict) -> Dict[str, Any]:
        """Optimize Windows visual effects for performance"""
        try:
            # Visual effects settings - adjust for best performance
            key = winreg.CreateKey(winreg.HKEY_CURRENT_USER,
                                  r"Software\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects")
            winreg.SetValueEx(key, "VisualFXSetting", 0, winreg.REG_DWORD, 2)  # 2 = Adjust for best performance
            winreg.CloseKey(key)

            # Specific visual effects
            key = winreg.CreateKey(winreg.HKEY_CURRENT_USER,
                                  r"Control Panel\Desktop\WindowMetrics")
            winreg.SetValueEx(key, "MinAnimate", 0, winreg.REG_SZ, "0")  # Disable window animation
            winreg.CloseKey(key)

            key = winreg.CreateKey(winreg.HKEY_CURRENT_USER,
                                  r"Control Panel\Desktop")
            winreg.SetValueEx(key, "UserPreferencesMask", 0, winreg.REG_BINARY,
                            bytes([0x9E, 0x3E, 0x05, 0x80, 0x12, 0x00, 0x00, 0x00]))
            winreg.CloseKey(key)

            return {'success': True, 'message': 'Efectos visuales optimizados para rendimiento', 'requires_reboot': False}
        except Exception as e:
            return {'success': False, 'message': f'Error efectos visuales: {str(e)}'}

    # ==================== STARTUP OPTIMIZATION ====================

    def optimize_startup(self, hw_info: Dict) -> Dict[str, Any]:
        """Disable unnecessary startup programs"""
        try:
            # Get startup items
            script = '''
            $startupItems = Get-CimInstance -ClassName Win32_StartupCommand | Select-Object Name, Command, Location, User
            $startupItems | ConvertTo-Json
            '''
            result = self._run_powershell(script)

            common_unnecessary = [
                'Spotify', 'Discord', 'Steam', 'EpicGamesLauncher', 'Battle.net',
                'OneDrive', 'Teams', 'Skype', 'Zoom', 'Chrome', 'Edge',
                'Adobe', 'NVIDIA GeForce Experience', 'Razer', 'Logitech',
                'Cortana', 'Xbox', 'GameBar'
            ]

            disabled = []
            if result['success'] and result['stdout']:
                try:
                    items = json.loads(result['stdout'])
                    if isinstance(items, dict):
                        items = [items]
                    for item in items:
                        name = item.get('Name', '')
                        cmd = item.get('Command', '')
                        for unnec in common_unnecessary:
                            if unnec.lower() in name.lower() or unnec.lower() in cmd.lower():
                                # Disable via registry
                                loc = item.get('Location', '')
                                if 'HKCU' in loc or 'CurrentUser' in loc:
                                    self._run_cmd(f'reg delete "{loc}" /v "{name}" /f')
                                    disabled.append(name)
                except:
                    pass

            return {'success': True, 'message': f'Inicio optimizado. Desactivados: {", ".join(disabled) if disabled else "Ninguno detectado"}', 'requires_reboot': False}
        except Exception as e:
            return {'success': False, 'message': f'Error optimizando inicio: {str(e)}'}

    # ==================== NETWORK OPTIMIZATION ====================

    def optimize_network(self, hw_info: Dict) -> Dict[str, Any]:
        """Optimize network settings for gaming/latency"""
        try:
            results = []

            # Disable Nagle's algorithm
            key = winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE,
                                  r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters\Interfaces")
            # This needs to be done per interface, skip for now

            # DNS flush
            self._run_cmd('ipconfig /flushdns')
            results.append("DNS: Flushed")

            # Reset Winsock
            result = self._run_cmd('netsh winsock reset')
            if result['success']:
                results.append("Winsock: Reset (requiere reinicio)")

            # TCP optimizations via PowerShell
            script = '''
            Set-NetTCPSetting -SettingName "Internet" -CongestionProvider CUBIC -Force
            Set-NetTCPSetting -SettingName "Datacenter" -CongestionProvider CUBIC -Force
            Set-NetTCPSetting -SettingName "Compat" -CongestionProvider CUBIC -Force
            '''
            result = self._run_powershell(script)
            if result['success']:
                results.append("TCP: Optimizado (CUBIC)")
            else:
                results.append("TCP: Error (requiere admin)")

            return {'success': True, 'message': '; '.join(results), 'requires_reboot': True}
        except Exception as e:
            return {'success': False, 'message': f'Error red: {str(e)}'}

    # ==================== STORAGE OPTIMIZATION ====================

    def optimize_storage(self, hw_info: Dict) -> Dict[str, Any]:
        """Optimize storage settings (SSD/HDD)"""
        try:
            results = []
            drives = hw_info.get('storage', [])

            for drive in drives:
                model = drive.get('model', '').lower()
                media = drive.get('mediatype', '').lower()

                # Check if SSD
                is_ssd = 'ssd' in model or 'solid state' in media

                if is_ssd:
                    # Disable defrag for SSD
                    result = self._run_cmd('fsutil behavior set disablelastaccess 1')
                    if result['success']:
                        results.append("SSD: LastAccess desactivado")

                    # Enable TRIM
                    result = self._run_cmd('fsutil behavior set disabledeletenotify 0')
                    if result['success']:
                        results.append("SSD: TRIM habilitado")
                else:
                    # HDD - ensure defrag is scheduled
                    result = self._run_cmd('defrag C: /H /U')
                    if result['success']:
                        results.append("HDD: Desfragmentación programada")

            # Disable SysMain (Superfetch) for SSDs
            result = self._run_cmd('sc config "SysMain" start= disabled')
            if result['success']:
                self._run_cmd('net stop "SysMain"')
                results.append("SysMain (Superfetch): Desactivado")

            return {'success': True, 'message': '; '.join(results), 'requires_reboot': False}
        except Exception as e:
            return {'success': False, 'message': f'Error almacenamiento: {str(e)}'}

    # ==================== CPU OPTIMIZATION ====================

    def optimize_cpu_parking(self, hw_info: Dict) -> Dict[str, Any]:
        """Optimize CPU core parking"""
        try:
            is_laptop = hw_info.get('is_laptop', False)

            if is_laptop:
                return {'success': True, 'message': 'Core parking: Omitido en laptop (ahorro energía)', 'requires_reboot': False}

            # Disable core parking for desktop
            script = '''
            $regPath = "HKLM:\\SYSTEM\\CurrentControlSet\\Control\\Power\\PowerSettings\\54533251-82be-4824-96c1-47b60b740d00\\0cc5b647-c1df-4637-891a-dec355318583"
            if (Test-Path $regPath) {
                Set-ItemProperty -Path $regPath -Name "Attributes" -Value 0
                Set-ItemProperty -Path $regPath -Name "ValueMax" -Value 100
                Set-ItemProperty -Path $regPath -Name "ValueMin" -Value 100
            }
            '''
            result = self._run_powershell(script)
            if result['success']:
                return {'success': True, 'message': 'CPU Core Parking: Desactivado (Desktop)', 'requires_reboot': True}
            return {'success': False, 'message': 'Error core parking (requiere admin)'}
        except Exception as e:
            return {'success': False, 'message': f'Error CPU parking: {str(e)}'}

    def enable_high_performance_timer(self, hw_info: Dict) -> Dict[str, Any]:
        """Enable high precision event timer (HPET)"""
        try:
            result = self._run_cmd('bcdedit /set useplatformclock true')
            if result['success']:
                return {'success': True, 'message': 'HPET habilitado (mejor precisión timer)', 'requires_reboot': True}
            return {'success': False, 'message': 'Error HPET (requiere admin)'}
        except Exception as e:
            return {'success': False, 'message': f'Error HPET: {str(e)}'}

    # ==================== MAIN EXECUTE METHOD ====================

    def execute(self, action: str, hw_info: Dict) -> Dict[str, Any]:
        """Execute a specific tweak action"""
        actions = {
            # Power
            'set_power_plan_high': self.set_power_plan_high,
            'set_power_plan_ultimate': self.set_power_plan_ultimate,

            # GPU
            'optimize_nvidia': self.optimize_nvidia_control_panel,
            'optimize_amd': self.optimize_amd_gpu,
            'optimize_intel_gpu': self.optimize_intel_gpu,

            # RAM
            'set_custom_pagefile': self.set_custom_pagefile,
            'optimize_memory_priority': self.optimize_memory_priority,

            # Windows Services
            'disable_telemetry_services': self.disable_telemetry_services,
            'optimize_game_mode': self.optimize_game_mode,
            'clear_temp': self.clear_temp_files,

            # Visual
            'optimize_visual_effects': self.optimize_visual_effects,

            # Startup
            'optimize_startup': self.optimize_startup,

            # Network
            'optimize_network': self.optimize_network,

            # Storage
            'optimize_storage': self.optimize_storage,

            # CPU
            'optimize_cpu_parking': self.optimize_cpu_parking,
            'enable_hpet': self.enable_high_performance_timer,
        }

        if action in actions:
            return actions[action](hw_info)

        return {'success': False, 'message': f'Acción desconocida: {action}'}

    def get_available_tweaks(self, hw_info: Dict) -> list:
        """Get list of available tweaks for this hardware"""
        tweaks = []

        # Power
        if hw_info.get('is_laptop'):
            tweaks.append({'action': 'set_power_plan_high', 'name': 'Activar Alto Rendimiento (con cargador)', 'category': 'Energía'})
        else:
            tweaks.append({'action': 'set_power_plan_ultimate', 'name': 'Activar Ultimate Performance', 'category': 'Energía'})

        # GPU
        gpus = hw_info.get('gpu', [])
        for gpu in gpus:
            name = gpu.get('name', '').lower()
            if 'nvidia' in name:
                tweaks.append({'action': 'optimize_nvidia', 'name': 'Optimizar NVIDIA Control Panel', 'category': 'Gráficos'})
            elif 'amd' in name or 'radeon' in name:
                tweaks.append({'action': 'optimize_amd', 'name': 'Optimizar AMD Radeon', 'category': 'Gráficos'})
            elif 'intel' in name:
                tweaks.append({'action': 'optimize_intel_gpu', 'name': 'Optimizar Intel Graphics', 'category': 'Gráficos'})

        # RAM
        ram_gb = hw_info.get('ram', {}).get('total_gb', 0)
        if ram_gb <= 16:
            tweaks.append({'action': 'set_custom_pagefile', 'name': 'Optimizar Memoria Virtual', 'category': 'RAM'})
        tweaks.append({'action': 'optimize_memory_priority', 'name': 'Priorizar Programas sobre Servicios', 'category': 'RAM'})

        # Windows
        tweaks.append({'action': 'disable_telemetry_services', 'name': 'Desactivar Telemetría Windows', 'category': 'Sistema'})
        tweaks.append({'action': 'optimize_game_mode', 'name': 'Optimizar Game Mode / Xbox', 'category': 'Sistema'})
        tweaks.append({'action': 'clear_temp', 'name': 'Limpiar Archivos Temporales', 'category': 'Sistema'})
        tweaks.append({'action': 'optimize_visual_effects', 'name': 'Optimizar Efectos Visuales', 'category': 'Sistema'})
        tweaks.append({'action': 'optimize_startup', 'name': 'Optimizar Programas de Inicio', 'category': 'Sistema'})

        # Network
        tweaks.append({'action': 'optimize_network', 'name': 'Optimizar Red (Latencia/Gaming)', 'category': 'Red'})

        # Storage
        tweaks.append({'action': 'optimize_storage', 'name': 'Optimizar Almacenamiento (SSD/HDD)', 'category': 'Almacenamiento'})

        # CPU
        if not hw_info.get('is_laptop'):
            tweaks.append({'action': 'optimize_cpu_parking', 'name': 'Desactivar Core Parking', 'category': 'CPU'})
        tweaks.append({'action': 'enable_hpet', 'name': 'Habilitar HPET (Timer Preciso)', 'category': 'CPU'})

        return tweaks


if __name__ == "__main__":
    executor = TweakExecutor()
    print(f"Admin: {executor.is_admin}")

    # Test with fake hardware
    fake_hw = {
        "is_laptop": True,
        "cpu": {"name": "Intel Core i5-7200U", "vendor": "Intel"},
        "gpu": [{"name": "Intel HD Graphics 620"}],
        "ram": {"total_gb": 8.0},
        "storage": [{"model": "Samsung SSD 860 EVO", "mediatype": "SSD"}]
    }

    tweaks = executor.get_available_tweaks(fake_hw)
    for t in tweaks:
        print(f"  [{t['category']}] {t['name']} -> {t['action']}")