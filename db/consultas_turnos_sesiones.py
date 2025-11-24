# consultas_turnos_sesiones.py
# Funciones de backend que llaman exclusivamente a procedimientos SQL.

from db.conexion import obtener_conexion


# ------------------------------------------------------------
# TURNOS
# ------------------------------------------------------------

def obtener_turnos():
    con = obtener_conexion()
    cur = con.cursor()

    cur.execute("SELECT * FROM fn_listar_turnos();")

    data = [
        {"codigo_turno": r[0], "nombre_turno": r[1], "estado": r[2]}
        for r in cur.fetchall()
    ]

    con.close()
    return data


def crear_turno(nombre):
    con = obtener_conexion()
    cur = con.cursor()

    cur.execute("SELECT fn_crear_turno(%s);", (nombre,))
    con.commit()
    con.close()


def actualizar_turno(codigo, nombre, estado):
    con = obtener_conexion()
    cur = con.cursor()

    cur.execute("SELECT fn_actualizar_turno(%s, %s, %s);",
                (codigo, nombre, estado))

    con.commit()
    con.close()


def eliminar_turno(codigo):
    con = obtener_conexion()
    cur = con.cursor()

    cur.execute("SELECT fn_eliminar_turno(%s);", (codigo,))
    con.commit()
    con.close()


# ------------------------------------------------------------
# SESIONES
# ------------------------------------------------------------

def obtener_sesiones_por_turno(codigo_turno):
    con = obtener_conexion()
    cur = con.cursor()

    cur.execute("SELECT * FROM fn_listar_sesiones_por_turno(%s);", (codigo_turno,))

    data = [
        {"codigo_entrenamiento": r[0], "dia_semana": r[1], "hora_inicio": r[2]}
        for r in cur.fetchall()
    ]

    con.close()
    return data


def crear_sesion(codigo_turno, dia, hora):
    con = obtener_conexion()
    cur = con.cursor()

    cur.execute("SELECT fn_crear_sesion(%s, %s, %s);",
                (codigo_turno, dia, hora))

    con.commit()
    con.close()


def actualizar_sesion(codigo, dia, hora):
    con = obtener_conexion()
    cur = con.cursor()

    cur.execute("SELECT fn_actualizar_sesion(%s, %s, %s);",
                (codigo, dia, hora))

    con.commit()
    con.close()


def eliminar_sesion(codigo):
    con = obtener_conexion()
    cur = con.cursor()

    cur.execute("SELECT fn_eliminar_sesion(%s);", (codigo,))
    con.commit()
    con.close()
