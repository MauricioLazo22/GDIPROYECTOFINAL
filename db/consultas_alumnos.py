# db/consultas_alumnos.py

from typing import List, Dict, Optional
from db.conexion import obtener_conexion

DISCIPLINAS = ["Fútbol", "Vóley", "Básquet"]


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _rows_to_dicts(cur) -> List[Dict]:
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, fila)) for fila in cur.fetchall()]


# --------------------------------------------------------------------------- #
# Listados / filtros
# --------------------------------------------------------------------------- #
def obtener_turnos_activos() -> List[Dict]:
    sql = "SELECT codigo_turno, nombre_turno FROM public.fn_listar_turnos_activos();"
    conn = obtener_conexion()
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
            filas = cur.fetchall()
        return [{"codigo_turno": f[0], "nombre_turno": f[1]} for f in filas]
    finally:
        conn.close()


def obtener_sesiones_por_turno(codigo_turno: int) -> List[Dict]:
    conn = obtener_conexion()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT codigo_entrenamiento, dia_semana, hora_inicio
                FROM public.fn_listar_sesiones_por_turno(%s);
            """, (codigo_turno,))
            filas = cur.fetchall()
        return [
            {
                "codigo_entrenamiento": f[0],
                "dia_semana": f[1],
                "hora_inicio": str(f[2])[:-3]
            }
            for f in filas
        ]
    finally:
        conn.close()


def obtener_sesiones_deportista(codigo_deportista: int) -> List[Dict]:
    conn = obtener_conexion()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM public.fn_sesiones_deportista(%s);",
                        (codigo_deportista,))
            return _rows_to_dicts(cur)
    finally:
        conn.close()


def actualizar_sesiones_deportista(codigo_deportista: int, sesiones_ids: List[int]) -> None:
    """
    Llama al procedimiento SQL que asigna sesiones a un deportista.
    """
    conn = obtener_conexion()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT public.fn_asignar_sesiones_deportista(%s, %s);",
                (codigo_deportista, sesiones_ids)
            )
        conn.commit()
    finally:
        conn.close()


def filtrar_deportistas(
    busqueda: Optional[str] = None,
    disciplina: Optional[str] = None,
    codigo_turno: Optional[int] = None,
    estado: Optional[str] = None,
    estado_pago: Optional[str] = None,
) -> List[Dict]:

    sql = """
        SELECT
            codigo_deportista,
            nombres,
            apellido_paterno,
            apellido_materno,
            dni,
            fecha_nacimiento,
            estado,
            estado_pago,
            telefono,
            email,
            nombre_turno,
            disciplina
        FROM public.fn_filtrar_deportistas(%s, %s, %s, %s, %s);
    """

    conn = obtener_conexion()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (busqueda, disciplina, codigo_turno, estado, estado_pago))
            return _rows_to_dicts(cur)
    finally:
        conn.close()


# --------------------------------------------------------------------------- #
# Altas / modificaciones / bajas
# --------------------------------------------------------------------------- #
def crear_deportista(payload: Dict) -> int:
    conn = obtener_conexion()
    try:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT public.fn_insert_deportista(
                    %s,%s,%s,%s,%s,%s,%s,%s,%s,%s
                );
                """, (
                payload["codigo_turno"],
                payload["nombres"],
                payload["apellido_paterno"],
                payload["apellido_materno"],
                payload["dni"],
                payload["fecha_nacimiento"],
                payload["estado"],
                payload["estado_pago"],
                payload["telefono"],
                payload["email"],
            ))
            nuevo_id = cur.fetchone()[0]

            # Registrar disciplina
            cur.execute(
                "SELECT public.fn_insert_deportista_disciplina(%s,%s);",
                (nuevo_id, payload["disciplina"]),
            )

        conn.commit()
        return nuevo_id
    finally:
        conn.close()


def actualizar_deportista(payload: Dict) -> None:
    conn = obtener_conexion()
    try:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT public.fn_update_deportista(
                  %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s
                );
            """, (
                payload["codigo_deportista"],
                payload["codigo_turno"],
                payload["nombres"],
                payload["apellido_paterno"],
                payload["apellido_materno"],
                payload["dni"],
                payload["fecha_nacimiento"],
                payload["estado"],
                payload["estado_pago"],
                payload["telefono"],
                payload["email"],
            ))

            cur.execute(
                "DELETE FROM public.deportista_disciplina WHERE codigo_deportista = %s;",
                (payload["codigo_deportista"],))
            cur.execute(
                "SELECT public.fn_insert_deportista_disciplina(%s,%s)",
                (payload["codigo_deportista"], payload["disciplina"]),
            )

        conn.commit()
    finally:
        conn.close()


def eliminar_deportista(codigo_deportista: int) -> None:
    conn = obtener_conexion()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT public.fn_delete_deportista(%s);",
                        (codigo_deportista,))
        conn.commit()
    finally:
        conn.close()
