import os
import logging
import oracledb
from dotenv import load_dotenv
from pathlib import Path

ruta_env = Path(__file__).resolve().parent.parent / "bd.env"
load_dotenv(ruta_env)

class ConexionBD:
    def __init__(self):
        # Parten en None para que existan aunque falle la conexión
        self.conexion = None
        self.cursor = None

        # Las credenciales se leen de variables de entorno, no se escriben en el código
        user = os.environ.get("ORACLE_USER")
        password = os.environ.get("ORACLE_PASSWORD")
        dsn = os.environ.get("ORACLE_DSN")

        if not user or not password or not dsn:
            print("Faltan las variables de entorno de Oracle (ORACLE_USER, ORACLE_PASSWORD, ORACLE_DSN).")
            return

        try:
            self.conexion = oracledb.connect(user=user, password=password, dsn=dsn)
            self.cursor = self.conexion.cursor()
        except oracledb.DatabaseError as error:
            # El detalle va al log; en pantalla un mensaje general
            logging.error("No se pudo conectar a Oracle: %s", error)
            self.conexion = None
            print("No se pudo conectar a la base de datos. Revisa que Oracle esté encendido.")

    def cerrar(self):
        if self.cursor:
            self.cursor.close()
        if self.conexion:
            self.conexion.close()
