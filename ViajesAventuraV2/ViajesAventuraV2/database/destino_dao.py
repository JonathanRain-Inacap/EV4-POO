import logging
import oracledb

from database.conexion_bd import ConexionBD
from models.destino import Destino

class DestinoDAO:

    def insertar(self, destino):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            sql = """INSERT INTO destino (nombre, ubicacion, costo_base, disponible)
                     VALUES (:nombre, :ubicacion, :costo, :disp)"""
            # Oracle no tiene tipo booleano en tablas: True/False se guarda como 1/0
            c.cursor.execute(sql, nombre=destino.nombre, ubicacion=destino.ubicacion,
                             costo=destino.costo_base, disp=1 if destino.disponible else 0)
            c.conexion.commit()
            return True
        except oracledb.DatabaseError as error:
            logging.error("Oracle: %s", error)
            c.conexion.rollback()
            print("No se pudo registrar el destino.")
            return False
        finally:
            c.cerrar()

    def actualizar(self, destino):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            sql = """UPDATE destino SET nombre = :nombre, ubicacion = :ubicacion,
                            costo_base = :costo, disponible = :disp
                     WHERE id_destino = :id"""
            c.cursor.execute(sql, nombre=destino.nombre, ubicacion=destino.ubicacion,
                             costo=destino.costo_base, disp=1 if destino.disponible else 0, id=destino.id)
            # rowcount = cuántas filas cambió. 0 significa que ese id no existe.
            if c.cursor.rowcount == 0:
                print("No existe un destino con ese ID.")
                return False
            # Si cambió el costo, los paquetes que lo contienen deben recalcular su costo_total
            sql_paq = """UPDATE paquete SET costo_total = (
                            SELECT SUM(d.costo_base) FROM paquete_destino pd
                            JOIN destino d ON d.id_destino = pd.id_destino
                            WHERE pd.id_paquete = paquete.id_paquete)
                         WHERE id_paquete IN (SELECT id_paquete FROM paquete_destino WHERE id_destino = :id)"""
            c.cursor.execute(sql_paq, id=destino.id)
            # Un solo commit para los dos UPDATE: o se guardan ambos o ninguno
            c.conexion.commit()
            return True
        except oracledb.DatabaseError as error:
            logging.error("Oracle: %s", error)
            c.conexion.rollback()
            print("No se pudo modificar el destino.")
            return False
        finally:
            c.cerrar()

    def eliminar(self, id_destino):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            c.cursor.execute("DELETE FROM destino WHERE id_destino = :id", id=id_destino)
            if c.cursor.rowcount == 0:
                print("No existe un destino con ese ID.")
                return False
            c.conexion.commit()
            return True
        except oracledb.IntegrityError as error:
            # La llave foránea de paquete_destino impide borrar un destino usado en un paquete
            logging.error("Oracle (destino en uso): %s", error)
            c.conexion.rollback()
            print("No se puede eliminar: el destino está en uno o más paquetes. Márcalo como no disponible.")
            return False
        except oracledb.DatabaseError as error:
            logging.error("Oracle: %s", error)
            c.conexion.rollback()
            print("No se pudo eliminar el destino.")
            return False
        finally:
            c.cerrar()

    def listar(self):
        c = ConexionBD()
        lista = []
        if c.conexion is None:
            return lista
        try:
            c.cursor.execute("SELECT id_destino, nombre, ubicacion, costo_base, disponible FROM destino ORDER BY id_destino")
            for fila in c.cursor.fetchall():
                d = Destino(fila[1], fila[2], float(fila[3]), fila[4] == 1)
                d.id = fila[0]
                lista.append(d)
        except oracledb.DatabaseError as error:
            logging.error("Oracle: %s", error)
            print("No se pudo leer la lista de destinos.")
        finally:
            c.cerrar()
        return lista
