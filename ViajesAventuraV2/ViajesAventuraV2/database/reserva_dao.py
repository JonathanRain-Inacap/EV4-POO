import logging
from datetime import datetime
import oracledb

from database.conexion_bd import ConexionBD
from models.reserva import Reserva
from models.paquete import Paquete

def a_fecha(valor):
    return valor.date() if isinstance(valor, datetime) else valor

class ReservaDAO:

    def insertar(self, reserva):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            sql = """INSERT INTO reserva (id_cliente, id_paquete, fecha_reserva, estado, monto_total)
                     VALUES (:cliente, :paquete, :fecha, :estado, :monto)"""
            c.cursor.execute(sql, cliente=reserva.cliente.id, paquete=reserva.paquete.id,
                             fecha=reserva.fecha_reserva, estado=reserva.estado, monto=reserva.monto_total)
            c.conexion.commit()
            return True
        except oracledb.DatabaseError as error:
            logging.error("Oracle: %s", error)
            c.conexion.rollback()
            print("No se pudo registrar la reserva.")
            return False
        finally:
            c.cerrar()

    def listar_por_cliente(self, id_cliente):
        # Cada cliente ve solo SUS reservas (filtro :cliente)
        c = ConexionBD()
        lista = []
        if c.conexion is None:
            return lista
        try:
            sql = """SELECT r.id_reserva, r.fecha_reserva, r.estado, r.monto_total,
                            p.id_paquete, p.nombre, p.fecha_inicio, p.fecha_fin
                     FROM reserva r JOIN paquete p ON p.id_paquete = r.id_paquete
                     WHERE r.id_cliente = :cliente
                     ORDER BY r.fecha_reserva DESC, r.id_reserva DESC"""
            c.cursor.execute(sql, cliente=id_cliente)
            for fila in c.cursor.fetchall():
                p = Paquete(fila[5], a_fecha(fila[6]), a_fecha(fila[7]))
                p.id = fila[4]
                r = Reserva(None, p)
                r.id = fila[0]
                r.fecha_reserva = a_fecha(fila[1])
                r.estado = fila[2]
                r.monto_total = float(fila[3])
                lista.append(r)
        except oracledb.DatabaseError as error:
            logging.error("Oracle: %s", error)
            print("No se pudo leer el historial de reservas.")
        finally:
            c.cerrar()
        return lista

    def cambiar_estado(self, id_reserva, id_cliente, estado):
        # El WHERE con id_cliente impide que un cliente cancele reservas de otro
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            sql = """UPDATE reserva SET estado = :estado
                     WHERE id_reserva = :id AND id_cliente = :cliente AND estado = 'CONFIRMADA'"""
            c.cursor.execute(sql, estado=estado, id=id_reserva, cliente=id_cliente)
            if c.cursor.rowcount == 0:
                return False
            c.conexion.commit()
            return True
        except oracledb.DatabaseError as error:
            logging.error("Oracle: %s", error)
            c.conexion.rollback()
            print("No se pudo actualizar la reserva.")
            return False
        finally:
            c.cerrar()
