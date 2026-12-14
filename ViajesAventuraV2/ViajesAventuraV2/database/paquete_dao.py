import logging
from datetime import datetime
import oracledb

from database.conexion_bd import ConexionBD
from models.paquete import Paquete
from models.destino import Destino

def a_fecha(valor):
    # Oracle devuelve las columnas DATE como datetime (fecha + hora). Nos quedamos con la fecha.
    return valor.date() if isinstance(valor, datetime) else valor

class PaqueteDAO:

    def insertar(self, paquete):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            # RETURNING ... INTO pide a Oracle el id que acaba de generar (IDENTITY)
            nuevo_id = c.cursor.var(oracledb.NUMBER)
            sql = """INSERT INTO paquete (nombre, fecha_inicio, fecha_fin, costo_total)
                     VALUES (:nombre, :inicio, :fin, :costo)
                     RETURNING id_paquete INTO :nuevo_id"""
            c.cursor.execute(sql, nombre=paquete.nombre, inicio=paquete.fecha_inicio,
                             fin=paquete.fecha_fin, costo=paquete.costo_total, nuevo_id=nuevo_id)
            paquete.id = int(nuevo_id.getvalue()[0])
            # Se guarda cada destino del paquete en la tabla intermedia
            for d in paquete.destinos:
                c.cursor.execute("INSERT INTO paquete_destino (id_paquete, id_destino) VALUES (:p, :d)",
                                 p=paquete.id, d=d.id)
            # Un solo commit: si falla algún destino, no queda un paquete a medias
            c.conexion.commit()
            return True
        except oracledb.DatabaseError as error:
            logging.error("Oracle: %s", error)
            c.conexion.rollback()
            print("No se pudo crear el paquete.")
            return False
        finally:
            c.cerrar()

    def actualizar(self, paquete):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            sql = """UPDATE paquete SET nombre = :nombre, fecha_inicio = :inicio,
                            fecha_fin = :fin, costo_total = :costo
                     WHERE id_paquete = :id"""
            c.cursor.execute(sql, nombre=paquete.nombre, inicio=paquete.fecha_inicio,
                             fin=paquete.fecha_fin, costo=paquete.costo_total, id=paquete.id)
            if c.cursor.rowcount == 0:
                print("No existe un paquete con ese ID.")
                return False
            # Se reemplazan los destinos: se borran los anteriores y se insertan los nuevos
            c.cursor.execute("DELETE FROM paquete_destino WHERE id_paquete = :p", p=paquete.id)
            for d in paquete.destinos:
                c.cursor.execute("INSERT INTO paquete_destino (id_paquete, id_destino) VALUES (:p, :d)",
                                 p=paquete.id, d=d.id)
            c.conexion.commit()
            return True
        except oracledb.DatabaseError as error:
            logging.error("Oracle: %s", error)
            c.conexion.rollback()
            print("No se pudo modificar el paquete.")
            return False
        finally:
            c.cerrar()

    def eliminar(self, id_paquete):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            c.cursor.execute("DELETE FROM paquete WHERE id_paquete = :id", id=id_paquete)
            if c.cursor.rowcount == 0:
                print("No existe un paquete con ese ID.")
                return False
            c.conexion.commit()
            return True
        except oracledb.IntegrityError as error:
            logging.error("Oracle (paquete con reservas): %s", error)
            c.conexion.rollback()
            print("No se puede eliminar: el paquete tiene reservas registradas.")
            return False
        except oracledb.DatabaseError as error:
            logging.error("Oracle: %s", error)
            c.conexion.rollback()
            print("No se pudo eliminar el paquete.")
            return False
        finally:
            c.cerrar()

    def listar(self):
        # Trae paquetes y sus destinos en una sola consulta (JOIN) y los agrupa en Python
        c = ConexionBD()
        paquetes = {}
        if c.conexion is None:
            return []
        try:
            sql = """SELECT p.id_paquete, p.nombre, p.fecha_inicio, p.fecha_fin, p.costo_total,
                            d.id_destino, d.nombre, d.ubicacion, d.costo_base, d.disponible
                     FROM paquete p
                     LEFT JOIN paquete_destino pd ON pd.id_paquete = p.id_paquete
                     LEFT JOIN destino d ON d.id_destino = pd.id_destino
                     ORDER BY p.id_paquete, d.id_destino"""
            c.cursor.execute(sql)
            for fila in c.cursor.fetchall():
                # Diccionario {id_paquete: Paquete}: si el paquete ya se creó, solo se le agrega el destino
                if fila[0] not in paquetes:
                    p = Paquete(fila[1], a_fecha(fila[2]), a_fecha(fila[3]))
                    p.id = fila[0]
                    p.costo_total = float(fila[4])
                    paquetes[fila[0]] = p
                if fila[5] is not None:
                    d = Destino(fila[6], fila[7], float(fila[8]), fila[9] == 1)
                    d.id = fila[5]
                    paquetes[fila[0]].destinos.append(d)
        except oracledb.DatabaseError as error:
            logging.error("Oracle: %s", error)
            print("No se pudo leer la lista de paquetes.")
        finally:
            c.cerrar()
        return list(paquetes.values())
