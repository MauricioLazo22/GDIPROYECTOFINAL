from db.conexion import obtener_conexion

def reporte_asistencia(fecha_inicio, fecha_fin, disciplina, codigo_turno=None, codigo_sesion=None, estado="Todos"):
    conn = obtener_conexion()
    cur = conn.cursor()

    cur.execute("""
        SELECT *
        FROM fn_reporte_asistencia(%s, %s, %s, %s, %s, %s);
    """, (fecha_inicio, fecha_fin, disciplina, codigo_turno, codigo_sesion, estado))

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {
            "fecha": r[0],
            "disciplina": r[1],
            "turno": r[2],
            "sesion": r[3],
            "codigo_deportista": r[4],
            "nombre": r[5],
            "dni": r[6],
            "estado": r[7],
            "notas": r[8]
        }
        for r in rows
    ]
