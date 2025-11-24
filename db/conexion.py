# db/conexion.py

import psycopg2
import configparser
import os

def obtener_conexion():
    config = configparser.ConfigParser()

    # Cuando se ejecuta como .exe, __file__ apunta al interior del bundle.
    # Por eso subimos un nivel y buscamos config.ini en dist/
    base_path = os.path.dirname(os.path.abspath(__file__))
    ruta_config = os.path.join(base_path, "..", "config.ini")
    ruta_config = os.path.abspath(ruta_config)

    if not os.path.exists(ruta_config):
        raise FileNotFoundError(f"No se encontró config.ini en: {ruta_config}")

    config.read(ruta_config, encoding="utf-8")

    db = config["database"]

    return psycopg2.connect(
        host=db.get("host"),
        port=db.get("port"),
        dbname=db.get("name"),
        user=db.get("user"),
        password=db.get("password")
    )
