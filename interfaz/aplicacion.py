# interfaz/aplicacion.py

import os
import tkinter as tk
from tkinter import ttk

from interfaz.dashboard import DashboardFrame
from interfaz.alumnos import AlumnosFrame
from interfaz.asistencias import AsistenciasFrame
from interfaz.reportes import ReportesFrame
from interfaz.turnos_y_sesiones import TurnosSesionesFrame
from interfaz.estilos import configurar_estilos

# Para cargar el logo (soporta .png y .jpg)
try:
    from PIL import Image, ImageTk
    PIL_DISPONIBLE = True
except Exception:
    PIL_DISPONIBLE = False

RUTA_LOGO = os.path.join("recursos", "logo_club.jpg")


class VentanaPrincipal(tk.Toplevel):
    """
    Ventana principal tipo SPA.
    Contiene el menú superior y un contenedor donde se muestran
    las pantallas: Dashboard, Alumnos, Asistencias, Reportes, Turnos y Sesiones.
    """

    def __init__(self, master, usuario_info=None):
        super().__init__(master)

        self.usuario_info = usuario_info or {}
        self.title("Sistema de Control de Asistencias")
        self.geometry("1600x900")
        self.minsize(1400, 850)

        # Configurar estilos globales (oscuro)
        configurar_estilos(self)

        # Layout base
        self._crear_layout()

        # Crear e instanciar pantallas
        self._crear_frames()

        # Mostrar dashboard al inicio
        self.mostrar_frame("dashboard")

        # Cerrar todo al cerrar la principal
        self.protocol("WM_DELETE_WINDOW", self.cerrar_todo)

        # Centrar ventana
        self._centrar_ventana()

    # ------------------------------------------------------------------ #
    # Layout principal
    # ------------------------------------------------------------------ #
    def _crear_layout(self):
        # Frame raíz
        root_frame = ttk.Frame(self, style="App.TFrame")
        root_frame.pack(fill="both", expand=True)

        # Barra superior (logo + título + usuario)
        top_bar = ttk.Frame(root_frame, style="Nav.TFrame")
        top_bar.pack(side="top", fill="x")

        # Logo (a la izquierda del todo)
        self.logo_img = None
        if os.path.exists(RUTA_LOGO) and PIL_DISPONIBLE:
            try:
                img = Image.open(RUTA_LOGO)
                img = img.resize((22, 22), Image.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                logo_lbl = ttk.Label(top_bar, image=self.logo_img, style="NavLogo.TLabel")
                logo_lbl.pack(side="left", padx=(10, 6), pady=4)
            except Exception as e:
                print(f"[UI] Error cargando logo: {e}")

        # Título grande: CLUB DEPORTIVO TALENTOS AQP
        title_lbl = ttk.Label(
            top_bar,
            text="CLUB DEPORTIVO TALENTOS AQP",
            style="Title.TLabel",
        )
        title_lbl.pack(side="left", padx=(0, 8), pady=6)

        # Subtítulo: Sistema de control de asistencias
        subtitle_lbl = ttk.Label(
            top_bar,
            text="Sistema de control de asistencias",
            style="Subtitle.TLabel",
        )
        subtitle_lbl.pack(side="left", pady=6)

        # Info de usuario a la derecha
        nombre_usuario = self.usuario_info.get("username", "admin")
        user_lbl = ttk.Label(
            top_bar,
            text=f"Usuario: {nombre_usuario}",
            style="Body.TLabel",
        )
        user_lbl.pack(side="right", padx=12, pady=6)

        # Barra de navegación
        nav_bar = ttk.Frame(root_frame, style="Nav.TFrame")
        nav_bar.pack(side="top", fill="x")

        self.nav_buttons = {}

        def add_nav_button(texto, key):
            btn = ttk.Button(
                nav_bar,
                text=texto,
                style="Nav.TButton",
                command=lambda k=key: self.mostrar_frame(k)
            )
            btn.pack(side="left", padx=(0, 2), pady=4)
            self.nav_buttons[key] = btn

        add_nav_button("Dashboard", "dashboard")
        add_nav_button("Alumnos", "alumnos")
        add_nav_button("Asistencias", "asistencias")
        add_nav_button("Reportes", "reportes")
        add_nav_button("Turnos y sesiones", "turnos_y_sesiones")

        # Contenedor central para las pantallas
        self.container = ttk.Frame(root_frame, style="Content.TFrame")
        self.container.pack(fill="both", expand=True, padx=16, pady=(10, 16))

        self.frames = {}

    # ------------------------------------------------------------------ #
    # Crear instancias de cada pantalla
    # ------------------------------------------------------------------ #
    def _crear_frames(self):
        # Cada pantalla es un Frame hijo de self.container
        self.frames["dashboard"] = DashboardFrame(self.container, self)
        self.frames["alumnos"] = AlumnosFrame(self.container, self)
        self.frames["asistencias"] = AsistenciasFrame(self.container, self)
        self.frames["reportes"] = ReportesFrame(self.container, self)
        self.frames["turnos_y_sesiones"] = TurnosSesionesFrame(self.container, self)

        for frame in self.frames.values():
            frame.grid(row=0, column=0, sticky="nsew")

        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)

    # ------------------------------------------------------------------ #
    # Navegación entre pantallas
    # ------------------------------------------------------------------ #
    def mostrar_frame(self, key: str):
        frame = self.frames.get(key)
        if frame is None:
            return

        frame.tkraise()

        # Si el frame tiene un método refresh_data o recargar_datos, lo llamamos
        if hasattr(frame, "refresh_data") and callable(frame.refresh_data):
            try:
                frame.refresh_data()
            except Exception as e:
                print(f"[UI] Error al refrescar frame {key}: {e}")

        if hasattr(frame, "recargar_datos") and callable(frame.recargar_datos):
            try:
                frame.recargar_datos()
            except Exception as e:
                print(f"[UI] Error al recargar datos en frame {key}: {e}")

    # ------------------------------------------------------------------ #
    def _centrar_ventana(self):
        self.update_idletasks()
        ancho = self.winfo_width()
        alto = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.winfo_screenheight() // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def cerrar_todo(self):
        # Cierra la ventana raíz (login). Esto termina toda la app.
        try:
            self.master.destroy()
        except Exception:
            pass
