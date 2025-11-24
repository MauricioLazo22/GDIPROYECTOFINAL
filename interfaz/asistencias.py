import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import date

from db.consultas_asistencias import (
    listar_turnos_activados,
    listar_asistencias,
    guardar_asistencia
)

from db.consultas_alumnos import obtener_sesiones_por_turno


class AsistenciasFrame(ttk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent, style="Content.TFrame")
        self.controller = controller
        self._build_ui()

    # ---------------------------------------------------------------------
    def _build_ui(self):
        ttk.Label(self, text="Registro de Asistencias",
                  style="SectionTitle.TLabel").grid(
            row=0, column=0, columnspan=2,
            sticky="w", padx=20, pady=(10, 5)
        )

        ttk.Label(self, text="Seleccione filtros para iniciar el registro",
                  style="SectionSubtitle.TLabel").grid(
            row=1, column=0, columnspan=2,
            sticky="w", padx=20
        )

        filtros = ttk.Frame(self, style="Card.TFrame")
        filtros.grid(row=2, column=0, sticky="nw",
                     padx=20, pady=10, ipadx=10, ipady=10)

        # ========================= FECHA =========================
        ttk.Label(filtros, text="Fecha:", style="Body.TLabel").grid(row=0, column=0, sticky="w")
        self.txtFecha = DateEntry(filtros, width=12, date_pattern="yyyy-mm-dd")
        self.txtFecha.set_date(date.today())
        self.txtFecha.grid(row=1, column=0, sticky="w", pady=(0, 10))
        self.txtFecha.bind("<<DateEntrySelected>>", self._cambio_filtros)

        # ========================= DISCIPLINA ====================
        ttk.Label(filtros, text="Disciplina:", style="Body.TLabel").grid(row=2, column=0, sticky="w")
        self.cboDisciplina = ttk.Combobox(
            filtros, state="readonly", width=14,
            values=["Fútbol", "Vóley", "Básquet"]
        )
        self.cboDisciplina.grid(row=3, column=0, sticky="w", pady=(0, 10))
        self.cboDisciplina.bind("<<ComboboxSelected>>", self._cargar_turnos)

        # ========================= TURNO =========================
        ttk.Label(filtros, text="Turno:", style="Body.TLabel").grid(row=4, column=0, sticky="w")
        self.cboTurno = ttk.Combobox(filtros, state="disabled", width=14)
        self.cboTurno.grid(row=5, column=0, sticky="w", pady=(0, 10))
        self.cboTurno.bind("<<ComboboxSelected>>", self._cargar_sesiones)

        # ========================= SESIÓN ========================
        ttk.Label(filtros, text="Sesión:", style="Body.TLabel").grid(row=6, column=0, sticky="w")
        self.cboSesion = ttk.Combobox(filtros, state="disabled", width=14)
        self.cboSesion.grid(row=7, column=0, sticky="w", pady=(0, 10))
        self.cboSesion.bind("<<ComboboxSelected>>", self._mostrar_asistencia)

        # ========================= TOTAL =========================
        self.lblTotal = ttk.Label(filtros, text="", style="Body.TLabel")
        self.lblTotal.grid(row=8, column=0, sticky="w", pady=(10, 5))

        # ========================= BOTÓN GUARDAR =================
        self.btnGuardar = ttk.Button(
            filtros, text="Guardar asistencia",
            style="Primary.TButton",
            state="disabled",
            command=self._guardar
        )
        self.btnGuardar.grid(row=9, column=0, sticky="ew", pady=5)

        # =========================================================
        #                           TABLA
        # =========================================================
        self.tree = ttk.Treeview(
            self,
            columns=("ID", "Nombre", "DNI", "Estado", "Notas"),
            show="headings",
            height=22,
        )

        self.tree.heading("ID", text="ID")
        self.tree.heading("Nombre", text="Nombre completo")
        self.tree.heading("DNI", text="DNI")
        self.tree.heading("Estado", text="Estado")
        self.tree.heading("Notas", text="Notas")

        self.tree.column("ID", width=50)
        self.tree.column("Nombre", width=250)
        self.tree.column("DNI", width=80, anchor="center")
        self.tree.column("Estado", width=90, anchor="center")
        self.tree.column("Notas", width=220)

        self.tree.grid(row=2, column=1, sticky="nsew", padx=20, pady=10)

        # Doble clic para editar
        self.tree.bind("<Double-1>", self._editar_celda)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)

    # ---------------------------------------------------------------------
    def _cambio_filtros(self, *_):
        self._ocultar_formulario()

    def _cargar_turnos(self, *_):
        if not self.cboDisciplina.get():
            return

        turnos = listar_turnos_activados()
        self.turnos_data = {t["nombre_turno"]: t["codigo_turno"] for t in turnos}

        self.cboTurno.config(state="readonly")
        self.cboTurno["values"] = list(self.turnos_data.keys())
        self.cboTurno.set("")
        self.cboSesion.set("")
        self.cboSesion.config(state="disabled")
        self._ocultar_formulario()

    def _cargar_sesiones(self, *_):
        if not self.cboTurno.get():
            return

        codigo_turno = self.turnos_data[self.cboTurno.get()]
        sesiones = obtener_sesiones_por_turno(codigo_turno)

        self.sesiones_data = {
            f"{s['dia_semana']} {s['hora_inicio']}": s["codigo_entrenamiento"]
            for s in sesiones
        }

        self.cboSesion.config(state="readonly")
        self.cboSesion["values"] = list(self.sesiones_data.keys())
        self.cboSesion.set("")
        self._ocultar_formulario()

    def _mostrar_asistencia(self, *_):
        if not self._filtros_listos():
            return

        self._cargar_asistencia()
        self.btnGuardar.config(state="normal")

    def _filtros_listos(self):
        return all([
            self.txtFecha.get().strip(),
            self.cboDisciplina.get().strip(),
            self.cboTurno.get().strip(),
            self.cboSesion.get().strip()
        ])

    # ---------------------------------------------------------------------
    def _cargar_asistencia(self):
        self.tree.delete(*self.tree.get_children())

        codigo_sesion = self.sesiones_data[self.cboSesion.get()]
        fecha = self.txtFecha.get_date()
        disciplina = self.cboDisciplina.get()

        deportistas = listar_asistencias(
            codigo_sesion,
            fecha,
            disciplina
        )

        for dep in deportistas:
            self.tree.insert("", "end", values=(
                dep["codigo_deportista"],
                dep["nombre"],
                dep["dni"],
                dep["estado_asistencia"],
                dep["notas"]
            ))

        self.lblTotal.config(text=f"Total deportistas: {len(deportistas)}")

    # ---------------------------------------------------------------------
    #           ⭐ POPUP PARA EDITAR ESTADO O NOTAS
    # ---------------------------------------------------------------------
    def _editar_celda(self, event):
        item = self.tree.focus()
        if not item:
            return

        col = self.tree.identify_column(event.x)

        valores = list(self.tree.item(item, "values"))
        codigo_deportista = valores[0]

        # -------- Editar ESTADO (#4)
        if col == "#4":
            self._popup_estado(item, valores, codigo_deportista)
            return

        # -------- Editar NOTAS (#5)
        if col == "#5":
            self._popup_notas(item, valores, codigo_deportista)
            return

    # ---------------------------------------------------------------------
    def _popup_estado(self, item, valores, codigo_deportista):
        popup = tk.Toplevel(self)
        popup.title("Cambiar estado")
        popup.geometry("260x150")
        popup.transient(self)
        popup.grab_set()

        tk.Label(popup, text="Seleccione el nuevo estado:", font=("Segoe UI", 10)).pack(pady=10)

        cbo = ttk.Combobox(
            popup,
            values=["Asistió", "Faltó", "Justificado"],
            state="readonly",
            width=18
        )
        cbo.set(valores[3])
        cbo.pack(pady=5)

        def guardar():
            valores[3] = cbo.get()
            self.tree.item(item, values=valores)
            popup.destroy()

        ttk.Button(popup, text="Guardar", style="Primary.TButton",
                   command=guardar).pack(pady=10)

    # ---------------------------------------------------------------------
    def _popup_notas(self, item, valores, codigo_deportista):
        popup = tk.Toplevel(self)
        popup.title("Editar notas")
        popup.geometry("350x200")
        popup.transient(self)
        popup.grab_set()

        tk.Label(popup, text="Notas:", font=("Segoe UI", 10)).pack(pady=5)

        txt = tk.Text(popup, width=40, height=6)
        txt.pack()
        txt.insert("1.0", valores[4])

        def guardar():
            valores[4] = txt.get("1.0", "end").strip()
            self.tree.item(item, values=valores)
            popup.destroy()

        ttk.Button(popup, text="Guardar", style="Primary.TButton",
                   command=guardar).pack(pady=10)

    # ---------------------------------------------------------------------
    def _guardar(self):
        codigo_sesion = self.sesiones_data[self.cboSesion.get()]
        fecha = self.txtFecha.get_date()

        for item in self.tree.get_children():
            id_dep, _, _, estado, notas = self.tree.item(item)["values"]

            guardar_asistencia(
                codigo_sesion,
                [{
                    "codigo_deportista": id_dep,
                    "estado_asistencia": estado,
                    "notas": notas
                }],
                fecha
            )

        messagebox.showinfo("OK", "Asistencias guardadas correctamente")

    # ---------------------------------------------------------------------
    def _ocultar_formulario(self):
        self.tree.delete(*self.tree.get_children())
        self.lblTotal.config(text="")
        self.btnGuardar.config(state="disabled")
