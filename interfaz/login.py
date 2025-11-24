# interfaz/login.py

import os
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

from PIL import Image, ImageTk

from interfaz.aplicacion import VentanaPrincipal

RUTA_LOGO = os.path.join("recursos", "logo_club.jpg")


# ===========================================================
# USUARIOS DEFINIDOS DIRECTAMENTE EN CÓDIGO
# ===========================================================
USUARIOS = [
    {
        "username": "admin",
        "password": "admin123",
        "rol": "ADMIN"
    }
    # Si quieres más usuarios, solo agregas otro diccionario
]


class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Login - Sistema de Asistencias")
        self.geometry("430x360")
        self.resizable(False, False)
        self.configure(bg="#020617")

        self.usuarios = USUARIOS

        self._configurar_estilos()
        self._construir_ui()
        self._centrar_ventana()

    # --------------------------------------------------------
    def _configurar_estilos(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        color_bg = "#020617"
        color_texto = "#e5e7eb"
        color_texto_sec = "#9ca3af"
        color_btn = "#3b82f6"

        style.configure("Login.TFrame", background=color_bg)
        style.configure(
            "LoginTitle.TLabel",
            background=color_bg,
            foreground=color_texto,
            font=("Segoe UI", 11, "bold")
        )
        style.configure(
            "LoginSubtitle.TLabel",
            background=color_bg,
            foreground=color_texto_sec,
            font=("Segoe UI", 9)
        )
        style.configure(
            "Login.TLabel",
            background=color_bg,
            foreground=color_texto,
            font=("Segoe UI", 9)
        )

        style.configure(
            "Login.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(10, 5),
            background=color_btn,
            foreground="white"
        )
        style.map(
            "Login.TButton",
            background=[("active", "#2563eb")]
        )

    # --------------------------------------------------------
    def _construir_ui(self):
        cont = ttk.Frame(self, padding=20, style="Login.TFrame")
        cont.place(relx=0.5, rely=0.5, anchor="center")

        # Logo
        if os.path.exists(RUTA_LOGO):
            try:
                img = Image.open(RUTA_LOGO)
                img.thumbnail((110, 110), Image.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                tk.Label(cont, image=self.logo_img, bg="#020617").pack(pady=(0, 8))
            except Exception:
                pass

        # Títulos
        ttk.Label(
            cont,
            text="Club Deportivo Talentos AQP",
            style="LoginTitle.TLabel"
        ).pack()

        ttk.Label(
            cont,
            text="Sistema de control de asistencias",
            style="LoginSubtitle.TLabel"
        ).pack(pady=(0, 15))

        # Variables
        self.var_user = tk.StringVar()
        self.var_pass = tk.StringVar()

        # Usuario
        ttk.Label(cont, text="Usuario:", style="Login.TLabel").pack(anchor="w")
        ttk.Entry(cont, textvariable=self.var_user).pack(fill="x", pady=(0, 10))

        # Contraseña
        ttk.Label(cont, text="Contraseña:", style="Login.TLabel").pack(anchor="w")
        ttk.Entry(cont, textvariable=self.var_pass, show="*").pack(fill="x", pady=(0, 15))

        # Botón
        ttk.Button(
            cont, text="Ingresar",
            style="Login.TButton",
            command=self.intentar_login
        ).pack(fill="x")

        self.bind("<Return>", lambda e: self.intentar_login())

    # --------------------------------------------------------
    def intentar_login(self):
        username = self.var_user.get().strip()
        password = self.var_pass.get().strip()

        if not username or not password:
            messagebox.showwarning("Datos incompletos", "Ingrese usuario y contraseña.")
            return

        for u in self.usuarios:
            if u["username"] == username and u["password"] == password:
                self.abrir_aplicacion_principal(usuario=u)
                return

        messagebox.showerror("Error", "Usuario o contraseña incorrectos.")

    # --------------------------------------------------------
    def abrir_aplicacion_principal(self, usuario):
        self.withdraw()
        VentanaPrincipal(self, usuario_info=usuario)

    # --------------------------------------------------------
    def _centrar_ventana(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (w // 2)
        y = (self.winfo_screenheight() // 2) - (h // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")


if __name__ == "__main__":
    app = LoginWindow()
    app.mainloop()
