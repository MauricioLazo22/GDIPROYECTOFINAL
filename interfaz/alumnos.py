# interfaz/alumnos.py

import tkinter as tk
from tkinter import ttk, messagebox
from db.consultas_alumnos import (
    filtrar_deportistas,
    obtener_turnos_activos,
    obtener_sesiones_por_turno,
    obtener_sesiones_deportista,
    actualizar_sesiones_deportista,
    crear_deportista,
    actualizar_deportista,
    eliminar_deportista
)


class AlumnosFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, style="Content.TFrame")
        self.controller = controller

        self.sesiones_turno = []
        self._build_ui()
        self.cargar_turnos()
        self.cargar_filtros_iniciales()
        self.aplicar_filtros()

    # -------------------------------------------------------
    def _build_ui(self):
        self.configure(style="Content.TFrame")

        # 📌 Encabezado
        lbl_titulo = ttk.Label(self, text="Gestión de alumnos", style="SectionTitle.TLabel")
        lbl_titulo.grid(row=0, column=0, columnspan=12, sticky="w", padx=10, pady=(10, 2))

        lbl_desc = ttk.Label(self, text="Registro y mantenimiento de deportistas del club.",
                            style="SectionSubtitle.TLabel")
        lbl_desc.grid(row=1, column=0, columnspan=12, sticky="w", padx=10, pady=(0, 15))

        # 🔍 Buscador
        ttk.Label(self, text="Buscar por nombre, DNI, teléfono o email…", style="Body.TLabel")\
            .grid(row=2, column=0, sticky="w", padx=10)
        self.txt_search = ttk.Entry(self, width=40)
        self.txt_search.grid(row=3, column=0, columnspan=6, sticky="w", padx=10, pady=2)
        self.txt_search.bind("<KeyRelease>", lambda e: self.aplicar_filtros())

        # Filtros
        ttk.Label(self, text="Disciplina:", style="Body.TLabel").grid(row=4, column=0, sticky="w", padx=10)
        self.cboDisciplina = ttk.Combobox(self, state="readonly", width=14,
                                        values=["(Todas)", "Fútbol", "Vóley", "Básquet"])
        self.cboDisciplina.current(0)
        self.cboDisciplina.grid(row=5, column=0, sticky="w", padx=10)
        self.cboDisciplina.bind("<<ComboboxSelected>>", lambda e: self.aplicar_filtros())

        ttk.Label(self, text="Turno:", style="Body.TLabel").grid(row=4, column=1, sticky="w", padx=5)
        self.cboTurno = ttk.Combobox(self, state="readonly", width=16)
        self.cboTurno.grid(row=5, column=1, sticky="w", padx=5)
        self.cboTurno.bind("<<ComboboxSelected>>", self.on_turno_cambiado)

        ttk.Label(self, text="Sesión:", style="Body.TLabel").grid(row=4, column=2, sticky="w", padx=5)
        self.cboSesion = ttk.Combobox(self, state="readonly", width=16)
        self.cboSesion.grid(row=5, column=2, sticky="w", padx=5)
        self.cboSesion.bind("<<ComboboxSelected>>", lambda e: self.aplicar_filtros())
        self._mostrar_sesion(False)

        ttk.Label(self, text="Estado:", style="Body.TLabel").grid(row=4, column=3, sticky="w", padx=5)
        self.cboEstado = ttk.Combobox(self, state="readonly", width=14,
                                    values=["(Todos)", "Activo", "Inactivo"])
        self.cboEstado.current(0)
        self.cboEstado.grid(row=5, column=3, sticky="w", padx=5)
        self.cboEstado.bind("<<ComboboxSelected>>", lambda e: self.aplicar_filtros())

        ttk.Label(self, text="Estado de pago:", style="Body.TLabel").grid(row=4, column=4, sticky="w", padx=5)
        self.cboPago = ttk.Combobox(self, state="readonly", width=14,
                                    values=["(Todos)", "Pagado", "Pendiente"])
        self.cboPago.current(0)
        self.cboPago.grid(row=5, column=4, sticky="w", padx=5)
        self.cboPago.bind("<<ComboboxSelected>>", lambda e: self.aplicar_filtros())

        # Botones superiores
        ttk.Button(self, text="Nuevo", style="Primary.TButton",
                command=self.abrir_nuevo).grid(row=5, column=7, padx=8)
        ttk.Button(self, text="Editar", style="Primary.TButton",
                command=self.abrir_editar).grid(row=5, column=8, padx=8)
        ttk.Button(self, text="Eliminar", style="Primary.TButton",
                command=self.eliminar_seleccionado).grid(row=5, column=9, padx=8)

        ttk.Button(self, text="Aplicar filtros", style="Primary.TButton",
                command=self.aplicar_filtros).grid(row=5, column=10, padx=10)

        # Tabla
        columnas = (
            "id", "nombre", "dni", "fnacimiento", "disciplina", "turno", "sesiones",
            "estado", "estado_pago", "telefono", "email"
        )

        self.tabla = ttk.Treeview(self, columns=columnas, show="headings", height=23)
        self.tabla.grid(row=6, column=0, columnspan=12, sticky="nsew", padx=10, pady=15)

        scroll_y = ttk.Scrollbar(self, orient="vertical", command=self.tabla.yview)
        scroll_y.grid(row=6, column=12, sticky="ns")
        self.tabla.configure(yscrollcommand=scroll_y.set)

        headers = [
            ("id", "ID"), ("nombre", "Nombre completo"), ("dni", "DNI"),
            ("fnacimiento", "F. nac."), ("disciplina", "Disciplina"),
            ("turno", "Turno"), ("sesiones", "Sesiones Asignadas"),
            ("estado", "Estado"), ("estado_pago", "Estado pago"),
            ("telefono", "Teléfono"), ("email", "Email"),
        ]

        for col, text in headers:
            self.tabla.heading(col, text=text)

        # 📌 Nuevas dimensiones
        self.tabla.column("id", width=55, anchor="center")
        self.tabla.column("nombre", width=220)
        self.tabla.column("dni", width=85, anchor="center")
        self.tabla.column("fnacimiento", width=105, anchor="center")
        self.tabla.column("disciplina", width=95, anchor="center")
        self.tabla.column("turno", width=105, anchor="center")
        self.tabla.column("sesiones", width=320)
        self.tabla.column("estado", width=80, anchor="center")
        self.tabla.column("estado_pago", width=110, anchor="center")
        self.tabla.column("telefono", width=110, anchor="center")
        self.tabla.column("email", width=260)

        # Expansión dinámica
        for c in range(12):
            self.grid_columnconfigure(c, weight=1)
        self.grid_rowconfigure(6, weight=1)


    # -------------------------------------------------------
    def _mostrar_sesion(self, visible: bool):
        state = "normal" if visible else "hidden"
        self.cboSesion.grid_remove() if not visible else self.cboSesion.grid()

    # -------------------------------------------------------
    def cargar_turnos(self):
        turnos = obtener_turnos_activos()
        valores = ["(Todos)"] + [t["nombre_turno"] for t in turnos]
        self.cboTurno["values"] = valores
        self.cboTurno.current(0)

    def cargar_filtros_iniciales(self):
        self.cboDisciplina.current(0)
        self.cboTurno.current(0)
        self.cboEstado.current(0)
        self.cboPago.current(0)
        self._mostrar_sesion(False)

    # -------------------------------------------------------
    def on_turno_cambiado(self, evt=None):
        turno = self.cboTurno.get()
        if turno == "(Todos)":
            self._mostrar_sesion(False)
            self.aplicar_filtros()
            return

        turnos = obtener_turnos_activos()
        turno_id = next((t["codigo_turno"] for t in turnos if t["nombre_turno"] == turno), None)
        sesiones = obtener_sesiones_por_turno(turno_id)
        self.sesiones_turno = sesiones

        valores = ["(Todas)"] + [
            f'{s["dia_semana"]} {s["hora_inicio"]}' for s in sesiones
        ]

        self.cboSesion["values"] = valores
        self.cboSesion.current(0)
        self._mostrar_sesion(True)
        self.aplicar_filtros()

    # -------------------------------------------------------
    def _get_turno_id(self, nombre):
        if not nombre or nombre == "(Todos)": return None
        for t in obtener_turnos_activos():
            if t["nombre_turno"] == nombre:
                return t["codigo_turno"]
        return None

    # -------------------------------------------------------
    def aplicar_filtros(self):
        bus = self.txt_search.get().strip() or None
        disc = None if self.cboDisciplina.get() == "(Todas)" else self.cboDisciplina.get()
        turno_id = self._get_turno_id(self.cboTurno.get())
        est = None if self.cboEstado.get() == "(Todos)" else self.cboEstado.get()
        pago = None if self.cboPago.get() == "(Todos)" else self.cboPago.get()

        datos = filtrar_deportistas(bus, disc, turno_id, est, pago)
        self._cargar_tabla(datos)

    # -------------------------------------------------------
    def _cargar_tabla(self, datos):
        self.tabla.delete(*self.tabla.get_children())

        filtro_sesion = self.cboSesion.get()
        filtrar_sesion = filtro_sesion != "(Todas)" and filtro_sesion != ""

        for d in datos:
            sesiones = obtener_sesiones_deportista(d["codigo_deportista"])
            sesiones_str = ", ".join([f'{s["dia_semana"]} {s["hora_inicio"]}' for s in sesiones]) or "–"

            if filtrar_sesion and filtro_sesion not in sesiones_str:
                continue

            self.tabla.insert("", "end", values=(
                d["codigo_deportista"],
                f'{d["apellido_paterno"]} {d["apellido_materno"]} {d["nombres"]}',
                d["dni"], d["fecha_nacimiento"], d["disciplina"],
                d["nombre_turno"], sesiones_str, d["estado"],
                d["estado_pago"], d["telefono"], d["email"]
            ))

    # ======================================================
    def abrir_nuevo(self):
        FormDeportista(self, "nuevo")

    def abrir_editar(self):
        item = self.tabla.selection()
        if not item:
            messagebox.showwarning("Atención", "Seleccione un alumno")
            return
        codigo = int(self.tabla.item(item[0], "values")[0])
        FormDeportista(self, "editar", codigo)

    def eliminar_seleccionado(self):
        item = self.tabla.selection()
        if not item:
            return

        codigo = int(self.tabla.item(item[0], "values")[0])
        if messagebox.askyesno("Confirmar", "¿Eliminar al deportista seleccionado?"):
            eliminar_deportista(codigo)
            self.aplicar_filtros()


# ============================================================
class FormDeportista(tk.Toplevel):
    def __init__(self, parent, modo, codigo=None):
        super().__init__(parent)
        self.parent = parent
        self.modo = modo
        self.codigo = codigo

        self.title("Nuevo alumno" if modo == "nuevo" else "Editar alumno")
        self.geometry("550x650")
        self.configure(bg="#020617")
        self.resizable(False, False)

        self._ui()
        self._cargar_turnos()
        if modo == "editar":
            self._cargar_datos()

    def _ui(self):
        pad = {'padx': 15, 'pady': 4}

        labels = [
            ("Nombres:", "txtNombres"),
            ("Apellido paterno:", "txtAP"),
            ("Apellido materno:", "txtAM"),
            ("DNI:", "txtDNI"),
            ("Fecha nacimiento (YYYY-MM-DD):", "txtFN"),
        ]

        row = 0
        for text, attr in labels:
            ttk.Label(self, text=text, style="Body.TLabel").grid(row=row, column=0, sticky="w", **pad)
            entry = ttk.Entry(self, width=30)
            entry.grid(row=row, column=1, **pad)
            setattr(self, attr, entry)
            row += 1

        ttk.Label(self, text="Disciplina:", style="Body.TLabel").grid(row=row, column=0, sticky="w", **pad)
        self.cboDisc = ttk.ComboBox = ttk.Combobox(self, state="readonly", width=27,
                                                  values=["Fútbol", "Vóley", "Básquet"])
        self.cboDisc.grid(row=row, column=1, **pad)
        row += 1

        ttk.Label(self, text="Turno:", style="Body.TLabel").grid(row=row, column=0, sticky="w", **pad)
        self.cboTurno = ttk.Combobox(self, state="readonly", width=27)
        self.cboTurno.grid(row=row, column=1, **pad)
        self.cboTurno.bind("<<ComboboxSelected>>", self._cargar_sesiones_turno)
        row += 1

        ttk.Label(self, text="Estado:", style="Body.TLabel").grid(row=row, column=0, sticky="w", **pad)
        self.cboEstado = ttk.Combobox(self, state="readonly", width=27,
                                      values=["Activo", "Inactivo"])
        self.cboEstado.grid(row=row, column=1, **pad)
        row += 1

        ttk.Label(self, text="Estado de pago:", style="Body.TLabel").grid(row=row, column=0, sticky="w", **pad)
        self.cboPago = ttk.Combobox(self, state="readonly", width=27,
                                    values=["Pagado", "Pendiente"])
        self.cboPago.grid(row=row, column=1, **pad)
        row += 1

        ttk.Label(self, text="Teléfono:", style="Body.TLabel").grid(row=row, column=0, sticky="w", **pad)
        self.txtTel = ttk.Entry(self, width=30)
        self.txtTel.grid(row=row, column=1, **pad)
        row += 1

        ttk.Label(self, text="Email:", style="Body.TLabel").grid(row=row, column=0, sticky="w", **pad)
        self.txtEmail = ttk.Entry(self, width=30)
        self.txtEmail.grid(row=row, column=1, **pad)
        row += 1

        ttk.Label(self, text="Sesiones asignadas:", style="Body.TLabel").grid(row=row, column=0, sticky="nw", padx=15)
        self.frmSesiones = ttk.Frame(self)
        self.frmSesiones.grid(row=row, column=1, padx=15, pady=4, sticky="w")
        row += 1

        ttk.Button(self, text="Cancelar", style="Primary.TButton",
                   command=self.destroy).grid(row=row, column=0, pady=30)
        ttk.Button(self, text="Guardar", style="Primary.TButton",
                   command=self._guardar).grid(row=row, column=1, pady=30)

        for c in range(2):
            self.grid_columnconfigure(c, weight=1)

    def _cargar_turnos(self):
        turnos = obtener_turnos_activos()
        valores = [t["nombre_turno"] for t in turnos]
        self.turnos = turnos
        self.cboTurno["values"] = valores

    def _cargar_sesiones_turno(self, event=None):
        turno_nombre = self.cboTurno.get()
        turno_id = next((t["codigo_turno"] for t in self.turnos if t["nombre_turno"] == turno_nombre), None)
        sesiones = obtener_sesiones_por_turno(turno_id)

        for w in self.frmSesiones.winfo_children():
            w.destroy()

        self.sesiones_checks = {}
        for i, s in enumerate(sesiones):
            var = tk.BooleanVar(value=False)
            txt = f'{s["dia_semana"]} {s["hora_inicio"]}'
            chk = ttk.Checkbutton(self.frmSesiones, text=txt, variable=var)
            chk.grid(row=i, column=0, sticky="w")
            self.sesiones_checks[s["codigo_entrenamiento"]] = var

    def _cargar_datos(self):
        datos = filtrar_deportistas()
        d = next(x for x in datos if x["codigo_deportista"] == self.codigo)

        self.txtNombres.insert(0, d["nombres"])
        self.txtAP.insert(0, d["apellido_paterno"])
        self.txtAM.insert(0, d["apellido_materno"])
        self.txtDNI.insert(0, d["dni"])
        self.txtFN.insert(0, d["fecha_nacimiento"])
        self.cboDisc.set(d["disciplina"])
        self.cboTurno.set(d["nombre_turno"])
        self.cboEstado.set(d["estado"])
        self.cboPago.set(d["estado_pago"])
        self.txtTel.insert(0, d["telefono"])
        self.txtEmail.insert(0, d["email"])

        self._cargar_sesiones_turno()
        sesiones_depor = obtener_sesiones_deportista(self.codigo)
        sesiones_ids = {s["codigo_entrenamiento"] for s in sesiones_depor}

        for sid, var in self.sesiones_checks.items():
            if sid in sesiones_ids:
                var.set(True)

    def _guardar(self):
        payload = {
            "codigo_deportista": self.codigo,
            "codigo_turno": next(t["codigo_turno"] for t in self.turnos if t["nombre_turno"] == self.cboTurno.get()),
            "nombres": self.txtNombres.get(),
            "apellido_paterno": self.txtAP.get(),
            "apellido_materno": self.txtAM.get(),
            "dni": self.txtDNI.get(),
            "fecha_nacimiento": self.txtFN.get(),
            "estado": self.cboEstado.get(),
            "estado_pago": self.cboPago.get(),
            "telefono": self.txtTel.get(),
            "email": self.txtEmail.get(),
            "disciplina": self.cboDisc.get()
        }

        if self.modo == "nuevo":
            nuevo_id = crear_deportista(payload)
            self._guardar_sesiones(nuevo_id)
        else:
            actualizar_deportista(payload)
            self._guardar_sesiones(self.codigo)

        self.parent.aplicar_filtros()
        self.destroy()

    def _guardar_sesiones(self, codigo_deportista):
        seleccionadas = [sid for sid, var in self.sesiones_checks.items() if var.get()]
        actualizar_sesiones_deportista(codigo_deportista, seleccionadas)
