#!/usr/bin/env python3
"""
GUI del Optimizador PC Universal
Interfaz gráfica moderna con modo guiado y automático
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import threading
import json
import platform
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import UniversalOptimizer
from tweak_executor import TweakExecutor


class OptimizerGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🚀 Optimizador PC Universal v2.0")
        self.root.geometry("1100x750")
        self.root.minsize(900, 600)

        # Style configuration
        self.setup_styles()

        # Variables
        self.optimizer = UniversalOptimizer()
        self.optimizer.set_log_callback(self.on_log)
        self.hardware_info = None
        self.optimization_plan = None
        self.current_mode = "guided"  # "guided" or "auto"
        self.auto_tweaks_selected = {}

        # Build UI
        self.build_ui()

        # Start hardware detection in background
        self.detect_hardware_async()

    def setup_styles(self):
        """Configure modern styling"""
        style = ttk.Style()
        style.theme_use('clam')

        # Colors
        self.colors = {
            'bg': '#1e1e2e',
            'fg': '#cdd6f4',
            'accent': '#89b4fa',
            'accent_hover': '#74c7ec',
            'success': '#a6e3a1',
            'warning': '#f9e2af',
            'error': '#f38ba8',
            'card': '#313244',
            'card_hover': '#45475a',
            'border': '#585b70'
        }

        # Configure styles
        style.configure('TFrame', background=self.colors['bg'])
        style.configure('TLabel', background=self.colors['bg'], foreground=self.colors['fg'], font=('Segoe UI', 10))
        style.configure('Title.TLabel', font=('Segoe UI', 16, 'bold'), foreground=self.colors['accent'])
        style.configure('Subtitle.TLabel', font=('Segoe UI', 11), foreground=self.colors['fg'])
        style.configure('Card.TFrame', background=self.colors['card'], relief='flat')
        style.configure('TButton', font=('Segoe UI', 10), padding=10)
        style.configure('Accent.TButton', font=('Segoe UI', 11, 'bold'))
        style.configure('TNotebook', background=self.colors['bg'], borderwidth=0)
        style.configure('TNotebook.Tab', font=('Segoe UI', 10, 'bold'), padding=[20, 10])
        style.map('TNotebook.Tab',
                  background=[('selected', self.colors['card']), ('active', self.colors['card_hover'])],
                  foreground=[('selected', self.colors['accent']), ('active', self.colors['fg'])])
        style.configure('TLabelframe', background=self.colors['card'], borderwidth=1, relief='solid')
        style.configure('TLabelframe.Label', background=self.colors['card'], foreground=self.colors['accent'], font=('Segoe UI', 10, 'bold'))
        style.configure('Treeview', background=self.colors['card'], foreground=self.colors['fg'],
                        fieldbackground=self.colors['card'], borderwidth=0, font=('Segoe UI', 9))
        style.configure('Treeview.Heading', background=self.colors['bg'], foreground=self.colors['accent'],
                        font=('Segoe UI', 9, 'bold'))
        style.map('Treeview', background=[('selected', self.colors['accent'])])
        style.configure('Horizontal.TProgressbar', background=self.colors['accent'], troughcolor=self.colors['bg'])
        style.configure('TCheckbutton', background=self.colors['card'], foreground=self.colors['fg'])
        style.map('TCheckbutton', background=[('active', self.colors['card_hover'])])

    def build_ui(self):
        """Build the main UI layout"""
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Header
        self.build_header(main_frame)

        # Notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        # Tabs
        self.build_hardware_tab()
        self.build_guided_tab()
        self.build_auto_tab()
        self.build_log_tab()
        self.build_settings_tab()

        # Status bar
        self.build_status_bar(main_frame)

        # Apply dark theme to root
        self.root.configure(bg=self.colors['bg'])

    def build_header(self, parent):
        """Build header with title and system info"""
        header = ttk.Frame(parent)
        header.pack(fill=tk.X, pady=(0, 10))

        # Title
        ttk.Label(header, text="🚀 Optimizador PC Universal", style='Title.TLabel').pack(side=tk.LEFT)

        # System info
        self.sys_info_var = tk.StringVar(value="Detectando hardware...")
        ttk.Label(header, textvariable=self.sys_info_var, style='Subtitle.TLabel').pack(side=tk.RIGHT)

        # Admin indicator
        self.admin_var = tk.StringVar(value="")
        admin_label = ttk.Label(header, textvariable=self.admin_var, style='Subtitle.TLabel')
        admin_label.pack(side=tk.RIGHT, padx=(0, 20))
        self.update_admin_indicator()

    def update_admin_indicator(self):
        """Update admin status indicator"""
        try:
            import ctypes
            is_admin = ctypes.windll.shell32.IsUserAnAdmin()
            if is_admin:
                self.admin_var.set("🛡️ Administrador")
            else:
                self.admin_var.set("⚠️ Usuario estándar (funcionalidad limitada)")
        except:
            self.admin_var.set("❓ Estado admin desconocido")

    def build_hardware_tab(self):
        """Build hardware detection tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="🖥️ Hardware")

        # Hardware tree
        tree_frame = ttk.LabelFrame(tab, text="Componentes Detectados")
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.hw_tree = ttk.Treeview(tree_frame, columns=('Value',), show='tree headings')
        self.hw_tree.heading('#0', text='Componente')
        self.hw_tree.heading('Value', text='Detalles')
        self.hw_tree.column('#0', width=250)
        self.hw_tree.column('Value', width=500)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.hw_tree.yview)
        self.hw_tree.configure(yscrollcommand=vsb.set)

        self.hw_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        vsb.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Buttons
        btn_frame = ttk.Frame(tab)
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        ttk.Button(btn_frame, text="🔄 Redetectar Hardware", command=self.detect_hardware_async).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Exportar JSON", command=self.export_hardware_json).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📊 Generar Reporte", command=self.generate_full_report).pack(side=tk.LEFT, padx=5)

    def build_guided_tab(self):
        """Build guided optimization tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="📖 Modo Guiado")

        # Info panel
        info_frame = ttk.LabelFrame(tab, text="¿Cómo funciona el modo guiado?")
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        info_text = ("El modo guiado te muestra paso a paso qué optimizaciones se recomiendan para tu hardware específico.\n"
                     "Cada paso incluye una explicación clara y puedes decidir si aplicarlo manualmente o dejar que el programa lo haga por ti.")
        ttk.Label(info_frame, text=info_text, wraplength=800, justify=tk.LEFT).pack(padx=10, pady=10)

        # Steps list
        steps_frame = ttk.LabelFrame(tab, text="Pasos de Optimización Recomendados")
        steps_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        # Treeview for steps
        columns = ('Category', 'Title', 'Description', 'Auto')
        self.guided_tree = ttk.Treeview(steps_frame, columns=columns, show='headings', selectmode='browse')

        self.guided_tree.heading('Category', text='Categoría')
        self.guided_tree.heading('Title', text='Optimización')
        self.guided_tree.heading('Description', text='Descripción')
        self.guided_tree.heading('Auto', text='Automático')

        self.guided_tree.column('Category', width=100, anchor=tk.CENTER)
        self.guided_tree.column('Title', width=250)
        self.guided_tree.column('Description', width=450)
        self.guided_tree.column('Auto', width=80, anchor=tk.CENTER)

        vsb = ttk.Scrollbar(steps_frame, orient="vertical", command=self.guided_tree.yview)
        self.guided_tree.configure(yscrollcommand=vsb.set)

        self.guided_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        vsb.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Double-click to view details
        self.guided_tree.bind('<Double-1>', self.on_guided_double_click)

        # Buttons
        btn_frame = ttk.Frame(tab)
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        ttk.Button(btn_frame, text="🔄 Actualizar Recomendaciones", command=self.refresh_guided).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="▶️ Aplicar Seleccionado", command=self.apply_selected_guided).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="⚡ Cambiar a Modo Automático", command=lambda: self.notebook.select(2)).pack(side=tk.RIGHT, padx=5)

    def build_auto_tab(self):
        """Build automatic optimization tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="⚡ Modo Automático")

        # Warning panel
        warn_frame = ttk.LabelFrame(tab, text="⚠️ Importante")
        warn_frame.pack(fill=tk.X, padx=10, pady=10)

        warn_text = ("El modo automático aplica todas las optimizaciones seleccionadas sin intervención.\n"
                     "Se recomienda crear un punto de restauración de Windows antes de continuar.\n"
                     "Algunos cambios requieren reinicio del sistema.")
        ttk.Label(warn_frame, text=warn_text, wraplength=800, justify=tk.LEFT, foreground=self.colors['warning']).pack(padx=10, pady=10)

        # Tweaks list with checkboxes
        tweaks_frame = ttk.LabelFrame(tab, text="Ajustes Disponibles para tu Hardware")
        tweaks_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        # Canvas with scrollbar for checkboxes
        canvas = tk.Canvas(tweaks_frame, bg=self.colors['card'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(tweaks_frame, orient="vertical", command=canvas.yview)
        self.auto_tweaks_container = ttk.Frame(canvas)

        self.auto_tweaks_container.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.auto_tweaks_container, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Progress
        progress_frame = ttk.Frame(tab)
        progress_frame.pack(fill=tk.X, padx=10, pady=5)

        self.auto_progress = ttk.Progressbar(progress_frame, mode='determinate')
        self.auto_progress.pack(fill=tk.X, pady=5)

        self.auto_status_var = tk.StringVar(value="Listo para optimizar")
        ttk.Label(progress_frame, textvariable=self.auto_status_var).pack()

        # Buttons
        btn_frame = ttk.Frame(tab)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text="☑️ Seleccionar Todo", command=self.select_all_auto).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="☐ Deseleccionar Todo", command=self.deselect_all_auto).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🛡️ Crear Punto de Restauración", command=self.create_restore_point).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🚀 EJECUTAR OPTIMIZACIÓN AUTOMÁTICA",
                   command=self.run_auto_optimization, style='Accent.TButton').pack(side=tk.RIGHT, padx=5)

    def build_log_tab(self):
        """Build log/console tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="📋 Registro")

        # Log display
        log_frame = ttk.LabelFrame(tab, text="Registro de Actividad")
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            bg='#181825',
            fg='#cdd6f4',
            font=('Consolas', 9),
            insertbackground='#cdd6f4',
            state=tk.DISABLED
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Configure tags for colors
        self.log_text.tag_config('success', foreground=self.colors['success'])
        self.log_text.tag_config('error', foreground=self.colors['error'])
        self.log_text.tag_config('warning', foreground=self.colors['warning'])
        self.log_text.tag_config('info', foreground=self.colors['accent'])
        self.log_text.tag_config('normal', foreground=self.colors['fg'])

        # Buttons
        btn_frame = ttk.Frame(tab)
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        ttk.Button(btn_frame, text="🗑️ Limpiar Registro", command=self.clear_log).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Guardar Log", command=self.save_log).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Copiar Todo", command=self.copy_log).pack(side=tk.LEFT, padx=5)

    def build_settings_tab(self):
        """Build settings tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="⚙️ Configuración")

        # Settings sections
        sections = [
            ("General", [
                ("auto_backup", "Crear punto de restauración automático", True),
                ("require_admin_check", "Verificar permisos de administrador al iniciar", True),
                ("auto_detect", "Detectar hardware automáticamente al abrir", True),
            ]),
            ("Optimización", [
                ("skip_laptop_oc", "Omitir overclock en laptops (solo undervolting)", True),
                ("aggressive_clean", "Limpieza agresiva de temporales", False),
                ("disable_telemetry", "Desactivar telemetría Windows", True),
                ("optimize_network", "Optimizar red para gaming", True),
            ]),
            ("Interfaz", [
                ("dark_mode", "Modo oscuro", True),
                ("show_tooltips", "Mostrar tooltips informativos", True),
                ("minimize_to_tray", "Minimizar a bandeja del sistema", False),
            ])
        ]

        self.settings_vars = {}

        for section_name, options in sections:
            frame = ttk.LabelFrame(tab, text=section_name)
            frame.pack(fill=tk.X, padx=10, pady=10)

            for key, label, default in options:
                var = tk.BooleanVar(value=default)
                self.settings_vars[key] = var
                cb = ttk.Checkbutton(frame, text=label, variable=var)
                cb.pack(anchor=tk.W, padx=15, pady=5)

        # Buttons
        btn_frame = ttk.Frame(tab)
        btn_frame.pack(fill=tk.X, padx=10, pady=20)

        ttk.Button(btn_frame, text="💾 Guardar Configuración", command=self.save_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🔄 Restablecer Valores", command=self.reset_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📁 Abrir Carpeta de Configuración", command=self.open_config_folder).pack(side=tk.LEFT, padx=5)

    def build_status_bar(self, parent):
        """Build status bar at bottom"""
        self.status_var = tk.StringVar(value="Iniciando...")
        status_bar = ttk.Frame(parent)
        status_bar.pack(fill=tk.X, pady=(10, 0))

        ttk.Label(status_bar, textvariable=self.status_var).pack(side=tk.LEFT)

        # Version
        ttk.Label(status_bar, text="v2.0.0 | Universal PC Optimizer", foreground=self.colors['border']).pack(side=tk.RIGHT)

    # ==================== EVENT HANDLERS ====================

    def on_log(self, message):
        """Handle log messages from optimizer"""
        self.root.after(0, lambda: self.append_log(message))

    def append_log(self, message):
        """Append message to log display"""
        self.log_text.config(state=tk.NORMAL)

        # Determine tag based on content
        tag = 'normal'
        if '✅' in message or 'éxito' in message.lower() or 'completado' in message.lower():
            tag = 'success'
        elif '❌' in message or 'error' in message.lower() or 'falló' in message.lower():
            tag = 'error'
        elif '⚠️' in message or 'advertencia' in message.lower() or 'requiere' in message.lower():
            tag = 'warning'
        elif '🔍' in message or '🧠' in message or '🚀' in message or '🏁' in message:
            tag = 'info'

        timestamp = datetime.now().strftime('%H:%M:%S')
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n", tag)
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def detect_hardware_async(self):
        """Detect hardware in background thread"""
        self.status_var.set("Detectando hardware...")
        self.append_log("🔍 Iniciando detección de hardware...")

        def worker():
            try:
                self.hardware_info = self.optimizer.detect_hardware()
                self.root.after(0, self.on_hardware_detected)
            except Exception as e:
                self.root.after(0, lambda: self.append_log(f"❌ Error detectando hardware: {e}"))
                self.root.after(0, lambda: self.status_var.set("Error en detección"))

        threading.Thread(target=worker, daemon=True).start()

    def on_hardware_detected(self):
        """Called when hardware detection completes"""
        self.update_hardware_tree()
        self.update_system_info()
        self.refresh_guided()
        self.refresh_auto_tweaks()
        self.status_var.set("Hardware detectado - Listo para optimizar")
        self.append_log("✅ Detección de hardware completada")

    def update_hardware_tree(self):
        """Update hardware tree view"""
        self.hw_tree.delete(*self.hw_tree.get_children())

        if not self.hardware_info:
            return

        hw = self.hardware_info

        # CPU
        cpu = hw.get('cpu', {})
        cpu_id = self.hw_tree.insert('', 'end', text='🖥️ Procesador (CPU)', values=('',))
        self.hw_tree.insert(cpu_id, 'end', text='Nombre', values=(cpu.get('name', 'Desconocido'),))
        self.hw_tree.insert(cpu_id, 'end', text='Fabricante', values=(cpu.get('vendor', 'Desconocido'),))
        self.hw_tree.insert(cpu_id, 'end', text='Núcleos', values=(f"{cpu.get('cores', 0)} físicos / {cpu.get('threads', 0)} lógicos",))
        self.hw_tree.insert(cpu_id, 'end', text='Frecuencia Base', values=(f"{cpu.get('clock_mhz', 0)} MHz",))

        # GPU
        gpus = hw.get('gpu', [])
        if gpus:
            gpu_parent = self.hw_tree.insert('', 'end', text='🎮 Tarjeta(s) Gráfica(s) (GPU)', values=('',))
            for i, gpu in enumerate(gpus):
                gpu_id = self.hw_tree.insert(gpu_parent, 'end', text=f'GPU {i+1}: {gpu.get("name", "Desconocida")}', values=('',))
                if gpu.get('adapterram'):
                    ram_mb = int(gpu['adapterram']) // (1024*1024)
                    self.hw_tree.insert(gpu_id, 'end', text='VRAM', values=(f"{ram_mb} MB",))
                if gpu.get('driverversion'):
                    self.hw_tree.insert(gpu_id, 'end', text='Driver', values=(gpu['driverversion'],))

        # RAM
        ram = hw.get('ram', {})
        ram_id = self.hw_tree.insert('', 'end', text='💾 Memoria RAM', values=('',))
        self.hw_tree.insert(ram_id, 'end', text='Total', values=(f"{ram.get('total_gb', 0)} GB",))
        self.hw_tree.insert(ram_id, 'end', text='Velocidad', values=(f"{ram.get('speed_mhz', 0)} MHz",))

        # Storage
        storage = hw.get('storage', [])
        if storage:
            stor_parent = self.hw_tree.insert('', 'end', text='💿 Almacenamiento', values=('',))
            for drive in storage:
                model = drive.get('model', 'Desconocido')
                size_gb = int(drive.get('size', 0)) // (1024*1024*1024) if drive.get('size', '').isdigit() else 0
                media = drive.get('mediatype', '')
                drive_id = self.hw_tree.insert(stor_parent, 'end', text=f'{model} ({size_gb} GB)', values=('',))
                self.hw_tree.insert(drive_id, 'end', text='Tipo', values=(media,))

        # System type
        sys_id = self.hw_tree.insert('', 'end', text='🖥️ Tipo de Equipo', values=('',))
        self.hw_tree.insert(sys_id, 'end', text='Formato', values=('Laptop' if hw.get('is_laptop') else 'Desktop',))

        # OS
        os_id = self.hw_tree.insert('', 'end', text='🪟 Sistema Operativo', values=('',))
        self.hw_tree.insert(os_id, 'end', text='Versión', values=(hw.get('os', 'Desconocido'),))

        # Expand all
        for item in self.hw_tree.get_children():
            self.hw_tree.item(item, open=True)

    def update_system_info(self):
        """Update system info in header"""
        if not self.hardware_info:
            return

        hw = self.hardware_info
        cpu_name = hw.get('cpu', {}).get('name', 'CPU Desconocida')
        ram_gb = hw.get('ram', {}).get('total_gb', 0)
        gpu_names = ', '.join([g.get('name', '') for g in hw.get('gpu', [])])
        dev_type = "Laptop" if hw.get('is_laptop') else "Desktop"

        self.sys_info_var.set(f"{dev_type} | {cpu_name} | {ram_gb}GB RAM | {gpu_names}")

    def refresh_guided(self):
        """Refresh guided mode recommendations"""
        if not self.hardware_info:
            self.append_log("⚠️ Primero detecta el hardware")
            return

        self.optimization_plan = self.optimizer.analyze_optimizations()

        # Clear tree
        self.guided_tree.delete(*self.guided_tree.get_children())

        # Add recommendations
        for rec in self.optimization_plan['recommendations']:
            auto_text = "✅ Sí" if rec.get('safe_for_auto') else "❌ Manual"
            self.guided_tree.insert('', 'end', values=(
                rec['category'],
                rec['title'],
                rec['desc'][:100] + '...' if len(rec['desc']) > 100 else rec['desc'],
                auto_text
            ), tags=('auto' if rec.get('safe_for_auto') else 'manual',))

        # Configure tags
        self.guided_tree.tag_configure('auto', foreground=self.colors['success'])
        self.guided_tree.tag_configure('manual', foreground=self.colors['warning'])

        self.append_log(f"📖 Modo guiado actualizado: {len(self.optimization_plan['recommendations'])} recomendaciones")

    def on_guided_double_click(self, event):
        """Show details on double-click"""
        item = self.guided_tree.selection()
        if not item:
            return

        idx = self.guided_tree.index(item[0])
        if self.optimization_plan and idx < len(self.optimization_plan['recommendations']):
            rec = self.optimization_plan['recommendations'][idx]
            self.show_guided_detail(rec)

    def show_guided_detail(self, rec):
        """Show detailed dialog for guided recommendation"""
        dialog = tk.Toplevel(self.root)
        dialog.title(f"📖 {rec['title']}")
        dialog.geometry("600x400")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()

        # Center
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - 300
        y = (dialog.winfo_screenheight() // 2) - 200
        dialog.geometry(f"+{x}+{y}")

        ttk.Label(dialog, text=rec['title'], style='Title.TLabel').pack(pady=15)
        ttk.Label(dialog, text=f"Categoría: {rec['category']}", style='Subtitle.TLabel').pack()

        desc_frame = ttk.LabelFrame(dialog, text="Descripción Completa")
        desc_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        desc_text = tk.Text(desc_frame, wrap=tk.WORD, bg=self.colors['card'], fg=self.colors['fg'],
                           font=('Segoe UI', 10), height=10)
        desc_text.insert(tk.END, rec['desc'])
        desc_text.config(state=tk.DISABLED)
        desc_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Buttons
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(fill=tk.X, padx=20, pady=15)

        if rec.get('safe_for_auto'):
            ttk.Button(btn_frame, text="⚡ Aplicar Automáticamente",
                      command=lambda: self.apply_single_guided(rec, dialog)).pack(side=tk.LEFT, padx=5)

        ttk.Button(btn_frame, text="📋 Copiar Instrucciones",
                  command=lambda: self.copy_to_clipboard(rec['desc'])).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cerrar", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)

    def apply_selected_guided(self):
        """Apply selected guided recommendation"""
        item = self.guided_tree.selection()
        if not item:
            messagebox.showinfo("Selección", "Selecciona una recomendación de la lista")
            return

        idx = self.guided_tree.index(item[0])
        if self.optimization_plan and idx < len(self.optimization_plan['recommendations']):
            rec = self.optimization_plan['recommendations'][idx]
            if rec.get('safe_for_auto'):
                self.apply_single_guided(rec)
            else:
                self.show_guided_detail(rec)

    def apply_single_guided(self, rec, dialog=None):
        """Apply a single guided recommendation"""
        if dialog:
            dialog.destroy()

        # Map recommendation to action
        action_map = {
            'Energía': 'set_power_plan_high',
            'Gráficos': 'optimize_nvidia',  # Will be determined by GPU
            'RAM': 'set_custom_pagefile',
            'Overclocking': None,  # Manual only
        }

        category = rec['category']
        action = action_map.get(category)

        if not action:
            messagebox.showinfo("Manual", "Esta optimización requiere pasos manuales. Ver detalles para instrucciones.")
            return

        # Determine correct GPU action
        if category == 'Gráficos':
            gpus = self.hardware_info.get('gpu', [])
            for gpu in gpus:
                name = gpu.get('name', '').lower()
                if 'nvidia' in name:
                    action = 'optimize_nvidia'
                elif 'amd' in name or 'radeon' in name:
                    action = 'optimize_amd'
                elif 'intel' in name:
                    action = 'optimize_intel_gpu'

        self.status_var.set(f"Aplicando: {rec['title']}...")
        self.append_log(f"⚙️ Aplicando: {rec['title']}")

        def worker():
            result = self.optimizer.executor.execute(action, self.hardware_info)
            self.root.after(0, lambda: self.on_tweak_result(rec['title'], result))

        threading.Thread(target=worker, daemon=True).start()

    def on_tweak_result(self, title, result):
        """Handle tweak execution result"""
        if result.get('success'):
            self.append_log(f"✅ {title}: {result.get('message', 'Completado')}")
            self.status_var.set(f"✅ {title} completado")
            if result.get('requires_reboot'):
                self.append_log("⚠️ Se requiere reinicio")
        else:
            self.append_log(f"❌ {title}: {result.get('message', 'Error')}")
            self.status_var.set(f"❌ Error en {title}")

    def refresh_auto_tweaks(self):
        """Refresh automatic mode tweaks list"""
        # Clear container
        for widget in self.auto_tweaks_container.winfo_children():
            widget.destroy()

        if not self.hardware_info:
            ttk.Label(self.auto_tweaks_container, text="Primero detecta el hardware",
                     foreground=self.colors['warning']).pack(pady=20)
            return

        # Get available tweaks
        executor = TweakExecutor()
        tweaks = executor.get_available_tweaks(self.hardware_info)

        # Group by category
        categories = {}
        for tweak in tweaks:
            cat = tweak['category']
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(tweak)

        # Create UI for each category
        for cat, cat_tweaks in categories.items():
            cat_frame = ttk.LabelFrame(self.auto_tweaks_container, text=cat)
            cat_frame.pack(fill=tk.X, padx=10, pady=5)

            for tweak in cat_tweaks:
                var = tk.BooleanVar(value=True)
                self.auto_tweaks_selected[tweak['action']] = var

                frame = ttk.Frame(cat_frame)
                frame.pack(fill=tk.X, padx=10, pady=3)

                cb = ttk.Checkbutton(frame, text=tweak['name'], variable=var)
                cb.pack(side=tk.LEFT, anchor=tk.W)

                # Add info button
                ttk.Button(frame, text="ℹ️", width=3,
                          command=lambda t=tweak: self.show_tweak_info(t)).pack(side=tk.RIGHT, padx=5)

        self.append_log(f"⚡ Modo automático: {len(tweaks)} ajustes disponibles")

    def show_tweak_info(self, tweak):
        """Show info about a tweak"""
        messagebox.showinfo(tweak['name'],
                           f"Acción: {tweak['action']}\nCategoría: {tweak['category']}\n\n"
                           "Este ajuste se aplicará automáticamente si está seleccionado.")

    def select_all_auto(self):
        """Select all auto tweaks"""
        for var in self.auto_tweaks_selected.values():
            var.set(True)

    def deselect_all_auto(self):
        """Deselect all auto tweaks"""
        for var in self.auto_tweaks_selected.values():
            var.set(False)

    def create_restore_point(self):
        """Create Windows restore point"""
        self.append_log("🛡️ Creando punto de restauración...")
        self.status_var.set("Creando punto de restauración...")

        def worker():
            script = '''
            Checkpoint-Computer -Description "Optimizador PC Universal - Pre-optimización" -RestorePointType "MODIFY_SETTINGS"
            '''
            result = self.optimizer.executor._run_powershell(script)
            self.root.after(0, lambda: self.on_restore_point_created(result))

        threading.Thread(target=worker, daemon=True).start()

    def on_restore_point_created(self, result):
        """Handle restore point creation result"""
        if result.get('success'):
            self.append_log("✅ Punto de restauración creado")
            self.status_var.set("Punto de restauración creado")
            messagebox.showinfo("Éxito", "Punto de restauración creado correctamente")
        else:
            self.append_log(f"❌ Error creando punto de restauración: {result.get('stderr', 'Desconocido')}")
            self.status_var.set("Error creando punto de restauración")
            messagebox.showerror("Error", "No se pudo crear el punto de restauración.\nRequiere permisos de administrador.")

    def run_auto_optimization(self):
        """Run automatic optimization with selected tweaks"""
        # Get selected tweaks
        selected = []
        for action, var in self.auto_tweaks_selected.items():
            if var.get():
                selected.append(action)

        if not selected:
            messagebox.showwarning("Sin selección", "Selecciona al menos un ajuste para aplicar")
            return

        # Confirm
        if not messagebox.askyesno("Confirmar",
                                   f"Se aplicarán {len(selected)} optimizaciones automáticamente.\n"
                                   "Algunos cambios requieren reinicio.\n\n"
                                   "¿Continuar?"):
            return

        # Disable UI during optimization
        self.set_auto_ui_state(False)
        self.auto_progress['value'] = 0
        self.auto_progress['maximum'] = len(selected)

        def worker():
            results = []
            for i, action in enumerate(selected):
                # Find tweak name
                tweak_name = action
                for cat_tweaks in self.optimizer.executor.get_available_tweaks(self.hardware_info):
                    if cat_tweaks['action'] == action:
                        tweak_name = cat_tweaks['name']
                        break

                self.root.after(0, lambda n=tweak_name: self.auto_status_var.set(f"Aplicando: {n} ({i+1}/{len(selected)})"))
                self.root.after(0, lambda v=i+1: setattr(self.auto_progress, 'value', v))

                result = self.optimizer.executor.execute(action, self.hardware_info)
                results.append({'action': action, 'name': tweak_name, **result})

            self.root.after(0, lambda: self.on_auto_complete(results))

        threading.Thread(target=worker, daemon=True).start()

    def on_auto_complete(self, results):
        """Handle automatic optimization completion"""
        self.set_auto_ui_state(True)

        successful = sum(1 for r in results if r['success'])
        failed = len(results) - successful
        requires_reboot = any(r.get('requires_reboot') for r in results)

        # Show summary
        summary = f"Optimización completada:\n✅ Exitosos: {successful}\n❌ Fallidos: {failed}"
        if requires_reboot:
            summary += "\n\n⚠️ Se requiere reinicio para aplicar algunos cambios"

        self.append_log(f"🏁 Auto completado: {successful}/{len(results)} exitosos")
        self.auto_status_var.set(f"Completado: {successful}/{len(results)} exitosos")

        if requires_reboot:
            self.auto_status_var.set(self.auto_status_var.get() + " | REINICIO REQUERIDO")

        messagebox.showinfo("Optimización Completada", summary)

        # Refresh guided tab (some settings may have changed)
        self.refresh_guided()

    def set_auto_ui_state(self, enabled):
        """Enable/disable auto mode UI"""
        state = 'normal' if enabled else 'disabled'
        for widget in self.auto_tweaks_container.winfo_children():
            self.set_widget_state(widget, state)

    def set_widget_state(self, widget, state):
        """Recursively set widget state"""
        try:
            widget.configure(state=state)
        except:
            pass
        for child in widget.winfo_children():
            self.set_widget_state(child, state)

    # ==================== UTILITY METHODS ====================

    def export_hardware_json(self):
        """Export hardware info as JSON"""
        if not self.hardware_info:
            messagebox.showwarning("Sin datos", "Primero detecta el hardware")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=f"hardware_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )

        if filepath:
            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(self.hardware_info, f, indent=2, ensure_ascii=False)
                self.append_log(f"📄 Hardware exportado a: {filepath}")
                messagebox.showinfo("Éxito", f"Hardware exportado a:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo exportar: {e}")

    def generate_full_report(self):
        """Generate full optimization report"""
        if not self.hardware_info:
            messagebox.showwarning("Sin datos", "Primero detecta el hardware")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=f"reporte_optimizacion_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )

        if filepath:
            self.optimizer.export_report(filepath)
            messagebox.showinfo("Éxito", f"Reporte generado en:\n{filepath}")

    def clear_log(self):
        """Clear log display"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)

    def save_log(self):
        """Save log to file"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile=f"log_optimizador_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )

        if filepath:
            try:
                content = self.log_text.get(1.0, tk.END)
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("Éxito", f"Log guardado en:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar: {e}")

    def copy_log(self):
        """Copy log to clipboard"""
        content = self.log_text.get(1.0, tk.END)
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        self.append_log("📋 Log copiado al portapapeles")

    def copy_to_clipboard(self, text):
        """Copy text to clipboard"""
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.append_log("📋 Texto copiado al portapapeles")

    def save_settings(self):
        """Save settings to file"""
        settings = {k: v.get() for k, v in self.settings_vars.items()}
        try:
            config_dir = os.path.join(os.environ.get('APPDATA', ''), 'OptimizadorPC')
            os.makedirs(config_dir, exist_ok=True)
            config_file = os.path.join(config_dir, 'settings.json')
            with open(config_file, 'w') as f:
                json.dump(settings, f, indent=2)
            self.append_log("⚙️ Configuración guardada")
            messagebox.showinfo("Éxito", "Configuración guardada")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {e}")

    def reset_settings(self):
        """Reset settings to defaults"""
        for var in self.settings_vars.values():
            var.set(True)
        self.append_log("🔄 Configuración restablecida")

    def open_config_folder(self):
        """Open config folder in explorer"""
        config_dir = os.path.join(os.environ.get('APPDATA', ''), 'OptimizadorPC')
        os.makedirs(config_dir, exist_ok=True)
        os.startfile(config_dir)

    def run(self):
        """Start the GUI main loop"""
        self.root.mainloop()


if __name__ == "__main__":
    app = OptimizerGUI()
    app.run()