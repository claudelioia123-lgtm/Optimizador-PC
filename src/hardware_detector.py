"""
Detector de Hardware Universal
Detecta procesador, GPU, RAM, almacenamiento y tipo de equipo (Laptop vs Desktop)
"""

import subprocess
import json
import re
import platform

class HardwareDetector:
    def __init__(self):
        self.info = {
            "os": "",
            "cpu": {},
            "gpu": [],
            "ram": {},
            "storage": [],
            "is_laptop": False,
            "motherboard": {}
        }

    def detect_all():
        detector = HardwareDetector()
        detector._get_os_info()
        detector._get_cpu_info()
        detector._get_gpu_info()
        detector._get_ram_info()
        detector._get_storage_info()
        detector._check_if_laptop()
        return detector.info

    def _get_os_info(self):
        self.info["os"] = f"{platform.system()} {platform.release()} ({platform.version()})"

    def _get_cpu_info(self):
        try:
            cmd = "wmic cpu get name, maxclockspeed, numberofcores, numberoflogicalprocessors /format:list"
            output = subprocess.check_output(cmd, shell=True, text=True)
            cpu_data = {}
            for line in output.strip().split('\n'):
                if '=' in line:
                    k, v = line.strip().split('=', 1)
                    cpu_data[k.lower()] = v

            name = cpu_data.get('name', 'Desconocido')
            cores = cpu_data.get('numberofcores', '0')
            threads = cpu_data.get('numberoflogicalprocessors', '0')
            clock = cpu_data.get('maxclockspeed', '0')

            # Identificar arquitectura/fabricante
            vendor = "Unknown"
            if "Intel" in name:
                vendor = "Intel"
            elif "AMD" in name:
                vendor = "AMD"

            self.info["cpu"] = {
                "name": name,
                "vendor": vendor,
                "cores": int(cores) if cores.isdigit() else 0,
                "threads": int(threads) if threads.isdigit() else 0,
                "clock_mhz": int(clock) if clock.isdigit() else 0
            }
        except Exception as e:
            self.info["cpu"] = {"error": str(e)}

    def _get_gpu_info(self):
        try:
            cmd = "wmic path win32_videocontroller get name, adapterram, driverversion /format:list"
            output = subprocess.check_output(cmd, shell=True, text=True)
            gpus = []
            current_gpu = {}

            for line in output.strip().split('\n'):
                line = line.strip()
                if not line and current_gpu:
                    gpus.append(current_gpu)
                    current_gpu = {}
                elif '=' in line:
                    k, v = line.split('=', 1)
                    current_gpu[k.lower()] = v
            if current_gpu:
                gpus.append(current_gpu)

            self.info["gpu"] = gpus
        except Exception as e:
            self.info["gpu"] = [{"error": str(e)}]

    def _get_ram_info(self):
        try:
            cmd = "wmic memorychip get capacity, speed, memorytype /format:list"
            output = subprocess.check_output(cmd, shell=True, text=True)
            total_bytes = 0
            speed = 0

            for line in output.strip().split('\n'):
                if '=' in line:
                    k, v = line.strip().split('=', 1)
                    if k.lower() == 'capacity' and v.isdigit():
                        total_bytes += int(v)
                    elif k.lower() == 'speed' and v.isdigit() and int(v) > speed:
                        speed = int(v)

            gb = round(total_bytes / (1024**3), 2)
            self.info["ram"] = {
                "total_gb": gb,
                "speed_mhz": speed
            }
        except Exception as e:
            self.info["ram"] = {"error": str(e)}

    def _get_storage_info(self):
        try:
            cmd = "wmic diskdrive get model, mediaType, size /format:list"
            output = subprocess.check_output(cmd, shell=True, text=True)
            drives = []
            current = {}
            for line in output.strip().split('\n'):
                line = line.strip()
                if not line and current:
                    drives.append(current)
                    current = {}
                elif '=' in line:
                    k, v = line.split('=', 1)
                    current[k.lower()] = v
            if current:
                drives.append(current)
            self.info["storage"] = drives
        except Exception as e:
            self.info["storage"] = [{"error": str(e)}]

    def _check_if_laptop(self):
        try:
            cmd = "wmic path win32_systemenclosure get chassistypes /format:list"
            output = subprocess.check_output(cmd, shell=True, text=True)
            # Chassis types: 8=Portable, 9=Laptop, 10=Notebook, 14=SubNotebook
            is_laptop = any(code in output for code in ["8", "9", "10", "14"])
            self.info["is_laptop"] = is_laptop
        except:
            self.info["is_laptop"] = False

if __name__ == "__main__":
    detector = HardwareDetector()
    info = detector.detect_all()
    print(json.dumps(info, indent=2))
