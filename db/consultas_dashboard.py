# db/consultas_dashboard.py
from typing import List, Dict, Any

import psycopg2
from db.conexion import obtener_conexion


def obtener_resumen_asistencias_hoy() -> Dict[str, int]:
    """
    Llama a la función SQL fn_resumen_asistencias_hoy() y
    devuelve un diccionario con:
      - total_registros
      - total_asistio
      - total_falto
      - total_justificado

    Esta info se usa en la tarjeta "Asistencias de hoy"
    del Dashboard.
    """
    datos = {
        "total_registros": 0,
        "total_asistio": 0,
        "total_falto": 0,
        "total_justificado": 0,
    }

    try:
        with obtener_conexion() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT total_registros,
                           total_asistio,
                           total_falto,
                           total_justificado
                    FROM public.fn_resumen_asistencias_hoy();
                    """
                )
                fila = cur.fetchone()
                if fila:
                    datos["total_registros"] = fila[0] or 0
                    datos["total_asistio"] = fila[1] or 0
                    datos["total_falto"] = fila[2] or 0
                    datos["total_justificado"] = fila[3] or 0

    except psycopg2.Error as e:
        print(f"[Dashboard] Error al obtener resumen de asistencias de hoy: {e}")

    return datos


def obtener_ultimos_deportistas(limit: int = 10) -> List[Dict[str, Any]]:
    """
    Llama a la función SQL fn_ultimos_deportistas(p_limit)
    y devuelve una lista de diccionarios con:

      - codigo_deportista
      - nombres
      - apellido_paterno
      - apellido_materno
      - dni
      - telefono
      - email
      - nombre_turno

    Esta info se muestra en la tarjeta "Últimos estudiantes inscritos"
    del Dashboard (limit 10 por defecto).
    """
    datos: List[Dict[str, Any]] = []

    try:
        with obtener_conexion() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        codigo_deportista,
                        nombres,
                        apellido_paterno,
                        apellido_materno,
                        dni,
                        telefono,
                        email,
                        nombre_turno
                    FROM public.fn_ultimos_deportistas(%s);
                    """,
                    (limit,),
                )

                filas = cur.fetchall()
                for fila in filas:
                    datos.append(
                        {
                            "codigo_deportista": fila[0],
                            "nombres": fila[1],
                            "apellido_paterno": fila[2],
                            "apellido_materno": fila[3],
                            "dni": fila[4],
                            "telefono": fila[5],
                            "email": fila[6],
                            "nombre_turno": fila[7],
                        }
                    )

    except psycopg2.Error as e:
        print(f"[Dashboard] Error al obtener últimos deportistas: {e}")

    return datos
