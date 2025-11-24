# interfaz/dashboard.py

import tkinter as tk
from tkinter import ttk, messagebox

from db.consultas_dashboard import (
    obtener_resumen_asistencias_hoy,
    obtener_ultimos_deportistas,
)


class DashboardFrame(ttk.Frame):
    """
    Pestaña 'Dashboard'.

    Muestra:
      - Resumen de asistencias de hoy (total, asistió, faltó, justificado).
      - Lista de últimos deportistas inscritos (máx. 10).
    """

    def __init__(self, parent, controller):
        # solo el contenedor al Frame base
        super().__init__(parent, style="Content.TFrame")

        self.controller = controller

        self._construir_ui()
        self.recargar_datos()

    # ------------------------------------------------------------------
    # Construcción de interfaz
    # ------------------------------------------------------------------
    def _construir_ui(self):
        # Título principal
        lbl_titulo = ttk.Label(
            self,
            text="Dashboard",
            style="SectionTitle.TLabel",
        )
        lbl_titulo.grid(row=0, column=0, columnspan=2, sticky="w", pady=(4, 0), padx=10)

        lbl_sub = ttk.Label(
            self,
            text="Resumen general del día.",
            style="SectionSubtitle.TLabel",
        )
        lbl_sub.grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 10), padx=10)

        # Contenedor principal de cards
        cont_cards = ttk.Frame(self, style="Content.TFrame")
        cont_cards.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=10, pady=(0, 12))

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        cont_cards.columnconfigure(0, weight=1)
        cont_cards.columnconfigure(1, weight=1)

        # ------------------ Card: Asistencias de hoy ------------------ #
        card_asist = ttk.Frame(cont_cards, style="Card.TFrame")
        card_asist.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ttk.Label(
            card_asist,
            text="Asistencias de hoy",
            style="CardTitle.TLabel",
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(4, 0))

        ttk.Label(
            card_asist,
            text="Resumen del día actual.",
            style="CardSubtitle.TLabel",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 8))

        # Total registros
        ttk.Label(card_asist, text="Total:", style="CardText.TLabel").grid(
            row=2, column=0, sticky="w", pady=(2, 0)
        )
        self.lbl_total_reg = ttk.Label(card_asist, text="0", style="CardText.TLabel")
        self.lbl_total_reg.grid(row=2, column=1, sticky="w", pady=(2, 0))

        # Asistió / Faltó / Justificado
        ttk.Label(card_asist, text="Asistió:", style="CardText.TLabel").grid(
            row=3, column=0, sticky="w", pady=(2, 0)
        )
        self.lbl_asistio = ttk.Label(card_asist, text="0", style="CardText.TLabel")
        self.lbl_asistio.grid(row=3, column=1, sticky="w", pady=(2, 0))

        ttk.Label(card_asist, text="Faltó:", style="CardText.TLabel").grid(
            row=4, column=0, sticky="w", pady=(2, 0)
        )
        self.lbl_falto = ttk.Label(card_asist, text="0", style="CardText.TLabel")
        self.lbl_falto.grid(row=4, column=1, sticky="w", pady=(2, 0))

        ttk.Label(card_asist, text="Justificado:", style="CardText.TLabel").grid(
            row=5, column=0, sticky="w", pady=(2, 4)
        )
        self.lbl_justificado = ttk.Label(card_asist, text="0", style="CardText.TLabel")
        self.lbl_justificado.grid(row=5, column=1, sticky="w", pady=(2, 4))

        # ---------------- Card: Últimos estudiantes ------------------- #
        card_ultimos = ttk.Frame(cont_cards, style="Card.TFrame")
        card_ultimos.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        ttk.Label(
            card_ultimos,
            text="Últimos inscritos",
            style="CardTitle.TLabel",
        ).grid(row=0, column=0, sticky="w", pady=(4, 0))

        ttk.Label(
            card_ultimos,
            text="Mostrando los últimos 10 registros.",
            style="CardSubtitle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(0, 8))

        # Treeview de últimos deportistas
        columnas = ("nombre", "dni", "telefono", "turno")
        self.tree_ultimos = ttk.Treeview(
            card_ultimos,
            columns=columnas,
            show="headings",
            height=10,
        )
        self.tree_ultimos.grid(row=2, column=0, sticky="nsew")

        # Encabezados
        self.tree_ultimos.heading("nombre", text="Nombre")
        self.tree_ultimos.heading("dni", text="DNI")
        self.tree_ultimos.heading("telefono", text="Teléfono")
        self.tree_ultimos.heading("turno", text="Turno")

        # Anchos aproximados
        self.tree_ultimos.column("nombre", width=220)
        self.tree_ultimos.column("dni", width=80, anchor="center")
        self.tree_ultimos.column("telefono", width=100, anchor="center")
        self.tree_ultimos.column("turno", width=90, anchor="center")

        # Scroll vertical
        scroll_y = ttk.Scrollbar(card_ultimos, orient="vertical", command=self.tree_ultimos.yview)
        self.tree_ultimos.configure(yscrollcommand=scroll_y.set)
        scroll_y.grid(row=2, column=1, sticky="ns")

        card_ultimos.rowconfigure(2, weight=1)
        card_ultimos.columnconfigure(0, weight=1)

        # ------------------- Botón de recarga ------------------------- #
        btn_refresh = ttk.Button(
            self,
            text="Actualizar datos",
            style="Primary.TButton",
            command=self.recargar_datos,
        )
        btn_refresh.grid(row=3, column=0, columnspan=2, pady=(0, 10), padx=10, sticky="e")

        # Expandir
        self.rowconfigure(2, weight=1)

    # ------------------------------------------------------------------
    # Lógica de recarga
    # ------------------------------------------------------------------
    def recargar_datos(self):
        """Recarga resumen de asistencias y lista de últimos deportistas."""
        try:
            # --- Resumen asistencias
            resumen = obtener_resumen_asistencias_hoy()
            self.lbl_total_reg.config(text=str(resumen["total_registros"]))
            self.lbl_asistio.config(text=str(resumen["total_asistio"]))
            self.lbl_falto.config(text=str(resumen["total_falto"]))
            self.lbl_justificado.config(text=str(resumen["total_justificado"]))

            # --- Últimos deportistas
            for item in self.tree_ultimos.get_children():
                self.tree_ultimos.delete(item)

            ultimos = obtener_ultimos_deportistas(limit=10)
            for dep in ultimos:
                nombre_completo = f"{dep['nombres']} {dep['apellido_paterno']} {dep['apellido_materno']}"
                self.tree_ultimos.insert(
                    "",
                    "end",
                    values=(
                        nombre_completo,
                        dep["dni"],
                        dep["telefono"],
                        dep["nombre_turno"],
                    ),
                )

        except Exception as e:
            print(f"[Dashboard] Error al recargar datos: {e}")
            messagebox.showerror(
                "Error",
                "Ocurrió un error al cargar los datos del dashboard.\n\n"
                "Revisa la conexión a la base de datos o consulta con soporte.",
            )

    # Alias por si la ventana llama a refresh_data
    def refresh_data(self):
        self.recargar_datos()
