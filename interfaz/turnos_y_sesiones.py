import tkinter as tk
from tkinter import ttk, messagebox

from db.consultas_turnos_sesiones import (
    obtener_turnos,
    crear_turno,
    actualizar_turno,
    eliminar_turno,
    obtener_sesiones_por_turno,
    crear_sesion,
    actualizar_sesion,
    eliminar_sesion,
)


class TurnosSesionesFrame(ttk.Frame):

    DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado"]
    HORAS = ["16:00", "17:30", "19:00"]

    def __init__(self, parent, controller):
        super().__init__(parent, style="Content.TFrame")
        self.controller = controller
        self.turno_seleccionado = None

        self._construir_ui()
        self._cargar_turnos()

    # ------------------------------------------------------------------ #
    def _construir_ui(self):
        ttk.Label(
            self,
            text="Gestión de Turnos y Sesiones",
            style="SectionTitle.TLabel"
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(10, 0))

        ttk.Label(
            self,
            text="Administre los turnos y horarios de entrenamiento.",
            style="SectionSubtitle.TLabel"
        ).grid(row=1, column=0, sticky="w", padx=20, pady=(0, 10))

        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        cont = ttk.Frame(self, style="Content.TFrame")
        cont.grid(row=2, column=0, padx=20, pady=10, sticky="nsew")
        cont.columnconfigure(0, weight=1)
        cont.columnconfigure(1, weight=2)
        cont.rowconfigure(1, weight=1)

        # ---------------- TURNOS ----------------
        ttk.Label(cont, text="Turnos", style="CardTitle.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 4)
        )

        self.tree_turnos = ttk.Treeview(
            cont,
            columns=("codigo", "nombre", "estado"),
            show="headings",
            height=15
        )
        self.tree_turnos.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        self.tree_turnos.heading("codigo", text="ID")
        self.tree_turnos.heading("nombre", text="Turno")
        self.tree_turnos.heading("estado", text="Estado")
        self.tree_turnos.column("codigo", width=50, anchor="center")

        self.tree_turnos.bind("<<TreeviewSelect>>", self._on_turno_selected)

        btns_turno = ttk.Frame(cont, style="Content.TFrame")
        btns_turno.grid(row=2, column=0, sticky="ew", pady=5)

        ttk.Button(btns_turno, text="Nuevo", command=self._nuevo_turno).grid(column=0, row=0, padx=2)
        ttk.Button(btns_turno, text="Editar", command=self._editar_turno).grid(column=1, row=0, padx=2)
        ttk.Button(btns_turno, text="Eliminar", command=self._eliminar_turno).grid(column=2, row=0, padx=2)

        # ---------------- SESIONES ----------------
        ttk.Label(cont, text="Sesiones del Turno Seleccionado", style="CardTitle.TLabel").grid(
            row=0, column=1, sticky="w", pady=(0, 4)
        )

        self.tree_sesiones = ttk.Treeview(
            cont,
            columns=("codigo", "dia", "hora"),
            show="headings",
            height=15
        )
        self.tree_sesiones.grid(row=1, column=1, sticky="nsew")
        self.tree_sesiones.heading("codigo", text="ID")
        self.tree_sesiones.heading("dia", text="Día")
        self.tree_sesiones.heading("hora", text="Hora")

        btns_sesion = ttk.Frame(cont, style="Content.TFrame")
        btns_sesion.grid(row=2, column=1, sticky="ew", pady=5)

        ttk.Button(btns_sesion, text="Nueva sesión", command=self._nueva_sesion).grid(column=0, row=0, padx=2)
        ttk.Button(btns_sesion, text="Editar sesión", command=self._editar_sesion).grid(column=1, row=0, padx=2)
        ttk.Button(btns_sesion, text="Eliminar sesión", command=self._eliminar_sesion).grid(column=2, row=0, padx=2)

    # ------------------------------------------------------------------ #
    def _cargar_turnos(self):
        for item in self.tree_turnos.get_children():
            self.tree_turnos.delete(item)

        data = obtener_turnos()
        for t in data:
            self.tree_turnos.insert("", "end",
                values=(t["codigo_turno"], t["nombre_turno"], t["estado"])
            )

    def _cargar_sesiones(self):
        for item in self.tree_sesiones.get_children():
            self.tree_sesiones.delete(item)

        if not self.turno_seleccionado:
            return

        data = obtener_sesiones_por_turno(self.turno_seleccionado)
        for s in data:
            self.tree_sesiones.insert("", "end",
                values=(s["codigo_entrenamiento"], s["dia_semana"], str(s["hora_inicio"]))
            )

    # ------------------------------------------------------------------ #
    def _on_turno_selected(self, event=None):
        item = self.tree_turnos.focus()
        if not item:
            return
        values = self.tree_turnos.item(item, "values")
        self.turno_seleccionado = int(values[0])
        self._cargar_sesiones()

    # ------------------------------------------------------------------ #
    # CRUD TURNOS
    def _nuevo_turno(self):
        self._modal_turno()

    def _editar_turno(self):
        item = self.tree_turnos.focus()
        if not item:
            return
        codigo, nombre, estado = self.tree_turnos.item(item, "values")
        self._modal_turno(int(codigo), nombre, estado)

    def _eliminar_turno(self):
        item = self.tree_turnos.focus()
        if not item:
            return
        codigo, nombre, _ = self.tree_turnos.item(item, "values")
        if messagebox.askyesno("Eliminar turno", f"¿Eliminar turno '{nombre}'?"):
            try:
                eliminar_turno(int(codigo))
                self._cargar_turnos()
                self.tree_sesiones.delete(*self.tree_sesiones.get_children())
            except Exception as e:
                messagebox.showerror("Error", f"No se puede eliminar: {e}")

    # Modal crear/editar turno
    def _modal_turno(self, codigo=None, nombre="", estado="Activo"):
        w = tk.Toplevel(self)
        w.title("Turno")
        w.configure(bg="#020617")
        w.geometry("300x160")
        w.resizable(False, False)

        var_nombre = tk.StringVar(value=nombre)
        var_estado = tk.StringVar(value=estado)

        ttk.Label(w, text="Nombre turno:", style="Body.TLabel").pack(pady=4)
        ttk.Entry(w, textvariable=var_nombre).pack(fill="x", padx=10)

        ttk.Label(w, text="Estado:", style="Body.TLabel").pack(pady=4)
        ttk.Combobox(w, state="readonly", values=["Activo", "Inactivo"],
                     textvariable=var_estado).pack(fill="x", padx=10)

        def guardar():
            nombre = var_nombre.get().strip()
            if not nombre:
                return messagebox.showwarning("Validación", "Ingrese nombre")

            if codigo:
                actualizar_turno(codigo, nombre, var_estado.get())
            else:
                crear_turno(nombre)
            w.destroy()
            self._cargar_turnos()

        ttk.Button(w, text="Guardar", style="Primary.TButton", command=guardar).pack(pady=10)

    # ------------------------------------------------------------------ #
    # CRUD SESIONES
    def _nueva_sesion(self):
        if not self.turno_seleccionado:
            return messagebox.showwarning("Aviso", "Seleccione un turno.")
        self._modal_sesion()

    def _editar_sesion(self):
        item = self.tree_sesiones.focus()
        if not item:
            return

        codigo, dia, hora = self.tree_sesiones.item(item, "values")
        self._modal_sesion(int(codigo), dia, hora)

    def _eliminar_sesion(self):
        item = self.tree_sesiones.focus()
        if not item:
            return

        codigo, dia, hora = self.tree_sesiones.item(item, "values")
        if messagebox.askyesno(
            "Eliminar sesión",
            f"¿Quitar {dia} - {hora}?"
        ):
            try:
                eliminar_sesion(int(codigo))
                self._cargar_sesiones()
            except Exception as e:
                messagebox.showerror("Error", f"No se puede eliminar: {e}")

    # Modal Sesión
    def _modal_sesion(self, codigo=None, dia="Lunes", hora="16:00"):
        w = tk.Toplevel(self)
        w.title("Sesión")
        w.configure(bg="#020617")
        w.geometry("300x200")
        w.resizable(False, False)

        var_dia = tk.StringVar(value=dia)
        var_hora = tk.StringVar(value=hora)

        ttk.Label(w, text="Día:", style="Body.TLabel").pack(pady=4)
        ttk.Combobox(w, values=self.DIAS, state="readonly",
                     textvariable=var_dia).pack(fill="x", padx=10)

        ttk.Label(w, text="Hora:", style="Body.TLabel").pack(pady=4)
        ttk.Combobox(w, values=self.HORAS, state="readonly",
                     textvariable=var_hora).pack(fill="x", padx=10)

        def guardar():
            dia_v = var_dia.get()
            hora_v = var_hora.get()

            if codigo:
                actualizar_sesion(codigo, dia_v, hora_v)
            else:
                crear_sesion(self.turno_seleccionado, dia_v, hora_v)

            w.destroy()
            self._cargar_sesiones()

        ttk.Button(w, text="Guardar", style="Primary.TButton",
                   command=guardar).pack(pady=10)
