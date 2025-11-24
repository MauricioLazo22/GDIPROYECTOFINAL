# interfaz/consultas_asistencias.py

import psycopg2
from db.conexion import obtener_conexion


def listar_turnos_activados():
    conn = obtener_conexion()
    cur = conn.cursor()
    cur.execute("SELECT codigo_turno, nombre_turno FROM public.fn_listar_turnos_activos();")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [{"codigo_turno": r[0], "nombre_turno": r[1]} for r in rows]


def listar_sesiones_turno_fecha(codigo_turno, fecha):
    conn = obtener_conexion()
    cur = conn.cursor()

    cur.execute("""
        SELECT codigo_entrenamiento, dia_semana, hora_inicio
        FROM public.fn_sesiones_turno_en_fecha(%s, %s);
    """, (codigo_turno, fecha))

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [{
        "codigo_entrenamiento": r[0],
        "descripcion": f"{r[1]} {str(r[2])[:5]}"
    } for r in rows]

def listar_asistencias(codigo_entrenamiento, fecha, disciplina):
    conn = obtener_conexion()
    cur = conn.cursor()

    cur.execute("""
        SELECT *
        FROM fn_asistencias_por_sesion(%s, %s, %s);
    """, (codigo_entrenamiento, fecha, disciplina))

    rows = cur.fetchall()
    conn.close()

    return [
        {
            "codigo_deportista": r[0],
            "nombre": f"{r[1]} {r[2]} {r[3]}",
            "dni": r[4],
            "estado_asistencia": r[5],
            "notas": r[6],
        }
        for r in rows
    ]


def guardar_asistencia(codigo_entrenamiento, lista, fecha):
    conn = obtener_conexion()
    cur = conn.cursor()

    for item in lista:
        cur.execute("""
            SELECT public.fn_upsert_asistencia(%s, %s, %s, %s, %s);
        """, (
            codigo_entrenamiento,
            item["codigo_deportista"],
            fecha,
            item["estado_asistencia"],
            item["notas"]
        ))

    conn.commit()
    cur.close()
    conn.close()
