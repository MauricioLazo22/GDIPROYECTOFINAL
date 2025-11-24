import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import date, datetime

from db.consultas_alumnos import obtener_sesiones_por_turno
from db.consultas_asistencias import listar_turnos_activados
from db.consultas_reportes import reporte_asistencia

# Exportación
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

# PDF
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Image
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors



class ReportesFrame(ttk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent, style="Content.TFrame")
        self.controller = controller
        self._build_ui()

    # ======================================================
    # UI
    # ======================================================
    def _build_ui(self):
        ttk.Label(self, text="Reportes de Asistencia",
                  style="SectionTitle.TLabel").grid(
            row=0, column=0, columnspan=2,
            sticky="w", padx=20, pady=(10, 5)
        )

        filtros = ttk.Frame(self, style="Card.TFrame")
        filtros.grid(row=1, column=0, sticky="nw",
                     padx=20, pady=10, ipadx=10, ipady=10)

        # ---------------- Fechas ----------------
        ttk.Label(filtros, text="Desde:", style="Body.TLabel").grid(row=0, column=0, sticky="w")
        self.txtDesde = DateEntry(filtros, width=12, date_pattern="yyyy-mm-dd")
        self.txtDesde.set_date(date.today())
        self.txtDesde.grid(row=1, column=0, sticky="w", pady=(0, 10))

        ttk.Label(filtros, text="Hasta:", style="Body.TLabel").grid(row=0, column=1, sticky="w", padx=(20, 0))
        self.txtHasta = DateEntry(filtros, width=12, date_pattern="yyyy-mm-dd")
        self.txtHasta.set_date(date.today())
        self.txtHasta.grid(row=1, column=1, sticky="w", pady=(0, 10))

        # ---------------- Disciplina ----------------
        ttk.Label(filtros, text="Disciplina:", style="Body.TLabel").grid(row=2, column=0, sticky="w")
        self.cboDisciplina = ttk.Combobox(
            filtros, state="readonly", width=14,
            values=["Fútbol", "Vóley", "Básquet"]
        )
        self.cboDisciplina.grid(row=3, column=0, sticky="w", pady=(0, 10))
        self.cboDisciplina.bind("<<ComboboxSelected>>", self._cargar_turnos)

        # ---------------- Turno ----------------
        ttk.Label(filtros, text="Turno:", style="Body.TLabel").grid(row=2, column=1, sticky="w")
        self.cboTurno = ttk.Combobox(filtros, state="disabled", width=14)
        self.cboTurno.grid(row=3, column=1, sticky="w", pady=(0, 10))
        self.cboTurno.bind("<<ComboboxSelected>>", self._cargar_sesiones)

        # ---------------- Sesión ----------------
        ttk.Label(filtros, text="Sesión:", style="Body.TLabel").grid(row=4, column=0, sticky="w")
        self.cboSesion = ttk.Combobox(filtros, state="disabled", width=26)
        self.cboSesion.grid(row=5, column=0, sticky="w", pady=(0, 10))

        # ---------------- Estado ----------------
        ttk.Label(filtros, text="Estado:", style="Body.TLabel").grid(row=4, column=1, sticky="w")
        self.cboEstado = ttk.Combobox(
            filtros, state="readonly", width=14,
            values=["Todos", "Asistió", "Faltó", "Justificado"]
        )
        self.cboEstado.grid(row=5, column=1, sticky="w", pady=(0, 10))
        self.cboEstado.set("Todos")

        # ---------------- Botones ----------------
        ttk.Button(filtros, text="Generar reporte",
                   style="Primary.TButton",
                   command=self._generar_reporte).grid(
            row=6, column=0, columnspan=2, sticky="ew", pady=10
        )

        ttk.Button(filtros, text="Exportar a Excel",
                   style="Primary.TButton",
                   command=self._exportar_excel).grid(
            row=7, column=0, columnspan=2, sticky="ew", pady=5
        )

        ttk.Button(filtros, text="Exportar a PDF",
                   style="Primary.TButton",
                   command=self._exportar_pdf).grid(
            row=8, column=0, columnspan=2, sticky="ew", pady=5
        )

        # ===================== TABLA ======================
        self.tree = ttk.Treeview(
            self,
            columns=("Fecha", "Disciplina", "Turno", "Sesión", "ID",
                     "Nombre", "DNI", "Estado", "Notas"),
            show="headings",
            height=22,
        )

        for col, txt in zip(
            self.tree["columns"],
            ["Fecha", "Disciplina", "Turno", "Sesión", "ID",
             "Nombre completo", "DNI", "Estado", "Notas"]
        ):
            self.tree.heading(col, text=txt)

        self.tree.column("Fecha", width=90)
        self.tree.column("Disciplina", width=100)
        self.tree.column("Turno", width=100)
        self.tree.column("Sesión", width=130)
        self.tree.column("ID", width=50)
        self.tree.column("Nombre", width=250)
        self.tree.column("DNI", width=80)
        self.tree.column("Estado", width=90)
        self.tree.column("Notas", width=200)

        self.tree.grid(row=1, column=1, sticky="nsew", padx=20, pady=10)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

    # ======================================================
    # Cargar combos
    # ======================================================
    def _cargar_turnos(self, *_):
        turnos = listar_turnos_activados()
        self.turnos_data = {t["nombre_turno"]: t["codigo_turno"] for t in turnos}

        self.cboTurno.config(state="readonly")
        self.cboTurno["values"] = list(self.turnos_data.keys())
        self.cboTurno.set("")
        self.cboSesion.set("")
        self.cboSesion.config(state="disabled")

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

    # ======================================================
    # Generar reporte
    # ======================================================
    def _generar_reporte(self):
        self.tree.delete(*self.tree.get_children())

        fecha_inicio = self.txtDesde.get_date()
        fecha_fin = self.txtHasta.get_date()
        disciplina = self.cboDisciplina.get()
        estado = self.cboEstado.get()

        codigo_turno = self.turnos_data.get(self.cboTurno.get(), None)
        codigo_sesion = self.sesiones_data.get(self.cboSesion.get(), None)

        datos = reporte_asistencia(
            fecha_inicio,
            fecha_fin,
            disciplina,
            codigo_turno,
            codigo_sesion,
            estado
        )

        self.datos_reporte = datos

        for r in datos:
            self.tree.insert("", "end", values=(
                r["fecha"], r["disciplina"], r["turno"], r["sesion"],
                r["codigo_deportista"], r["nombre"], r["dni"],
                r["estado"], r["notas"]
            ))

    # ======================================================
    # EXPORTAR A PDF
    # ======================================================
    def _exportar_pdf(self):
        if not getattr(self, "datos_reporte", None):
            messagebox.showwarning("Atención", "Primero genere un reporte.")
            return

        fecha_str = date.today().strftime("%Y-%m-%d")
        nombre_pdf = f"ReporteAsistencia_{fecha_str}.pdf"

        pdf = SimpleDocTemplate(nombre_pdf, pagesize=landscape(A4))
        story = []
        estilos = getSampleStyleSheet()

        # ----------- LOGO + TÍTULO -----------
        try:
            logo = Image("recursos/logo_club.jpg", width=80, height=80)
        except:
            logo = None

        titulo_principal = Paragraph(
            "<b>Club Deportivo Talentos Arequipa</b>",
            estilos["Title"]
        )

        subtitulo = Paragraph(
            f"Reporte de Asistencias<br/>Generado el {fecha_str}",
            estilos["Normal"]
        )

        if logo:
            encabezado = Table(
                [[logo, titulo_principal],
                 ["", subtitulo]],
                colWidths=[100, 500]
            )
        else:
            encabezado = Table(
                [["", titulo_principal],
                 ["", subtitulo]],
                colWidths=[100, 500]
            )

        encabezado.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ]))

        story.append(encabezado)
        story.append(Paragraph("<br/>", estilos["Normal"]))

        # ----------- TABLA ----------
        data = [["Fecha", "Disciplina", "Turno", "Sesión", "ID",
                 "Nombre", "DNI", "Estado", "Notas"]]

        for r in self.datos_reporte:
            data.append([
                str(r["fecha"]), r["disciplina"], r["turno"], r["sesion"],
                r["codigo_deportista"], r["nombre"], r["dni"],
                r["estado"], r["notas"]
            ])

        tabla = Table(data)
        tabla.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DDDDDD")),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ]))

        story.append(tabla)

        story.append(Paragraph("<br/>© Club Deportivo Talentos Arequipa – Reporte generado automáticamente",
                               estilos["Normal"]))

        pdf.build(story)
        messagebox.showinfo("Éxito", f"PDF generado:\n{nombre_pdf}")

    def _exportar_excel(self):
        if not getattr(self, "datos_reporte", None):
            messagebox.showwarning("Atención", "Primero genere un reporte.")
            return

        fecha_str = date.today().strftime("%Y-%m-%d")
        nombre_excel = f"ReporteAsistencia_{fecha_str}.xlsx"

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Asistencia"

        # ------------------- TÍTULOS -------------------
        ws.merge_cells("A1:I1")
        ws["A1"] = "Club Deportivo Talentos Arequipa"
        ws["A1"].font = Font(bold=True, size=16)
        ws["A1"].alignment = Alignment(horizontal="center")

        ws.merge_cells("A2:I2")
        ws["A2"] = f"Reporte de Asistencias – Generado el {fecha_str}"
        ws["A2"].alignment = Alignment(horizontal="center")

        # ------------------- Encabezados -------------------
        headers = ["Fecha", "Disciplina", "Turno", "Sesión", "ID",
                "Nombre", "DNI", "Estado", "Notas"]

        ws.append(headers)

        for col in range(1, len(headers) + 1):
            ws.cell(row=3, column=col).font = Font(bold=True)

        # ------------------- Datos -------------------
        for r in self.datos_reporte:
            ws.append([
                str(r["fecha"]),
                r["disciplina"],
                r["turno"],
                r["sesion"],
                r["codigo_deportista"],
                r["nombre"],
                r["dni"],
                r["estado"],
                r["notas"],
            ])

        # ================================
        # AJUSTAR ANCHO DE COLUMNAS (corregido)
        # ================================
        for col_cells in ws.iter_cols(min_row=3, max_row=ws.max_row):
            # Buscar primera celda NO combinada
            first_real_cell = None
            for cell in col_cells:
                if not isinstance(cell, openpyxl.cell.cell.MergedCell):
                    first_real_cell = cell
                    break

            if not first_real_cell:
                continue  # seguridad extra

            col_letter = first_real_cell.column_letter

            # Calcular máximo de la columna
            max_length = 0
            for cell in col_cells:
                try:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))
                except:
                    pass

            ws.column_dimensions[col_letter].width = max_length + 2

        # Guardar
        wb.save(nombre_excel)
        messagebox.showinfo("Éxito", f"Excel generado:\n{nombre_excel}")
