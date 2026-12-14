import logging
import oracledb

from database.conexion_bd import ConexionBD
from models.cliente import Cliente
from models.administrador import Administrador

class UsuarioDAO:

    def insertar(self, usuario):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            sql = """INSERT INTO usuario (nombre, email, password_hash, rol, rut, telefono, nivel_acceso)
                     VALUES (:nombre, :email, :passh, :rol, :rut, :telefono, :nivel)"""
            # getattr(objeto, "atributo", None) lee el atributo si existe; si no, usa None.
            # Así el mismo INSERT sirve para Cliente (tiene rut) y Administrador (tiene nivel_acceso).
            c.cursor.execute(sql, nombre=usuario.nombre, email=usuario.email, passh=usuario.password_hash,
                             rol=usuario.rol, rut=getattr(usuario, "rut", None),
                             telefono=getattr(usuario, "telefono", None),
                             nivel=getattr(usuario, "nivel_acceso", None))
            c.conexion.commit()
            return True
        except oracledb.IntegrityError as error:
            # Restricción UNIQUE: email o RUT repetido
            logging.error("Oracle (usuario repetido): %s", error)
            c.conexion.rollback()
            print("Ese email o RUT ya está registrado.")
            return False
        except oracledb.DatabaseError as error:
            logging.error("Oracle: %s", error)
            c.conexion.rollback()
            print("No se pudo registrar el usuario.")
            return False
        finally:
            c.cerrar()

    def buscar_por_email(self, email):
        # Retorna un Cliente o un Administrador según el rol, o None si no existe
        c = ConexionBD()
        if c.conexion is None:
            return None
        try:
            sql = """SELECT id_usuario, nombre, email, password_hash, rol, rut, telefono, nivel_acceso
                     FROM usuario WHERE email = :email"""
            c.cursor.execute(sql, email=email)
            fila = c.cursor.fetchone()
            if fila is None:
                return None
            if fila[4] == "ADMINISTRADOR":
                u = Administrador(fila[1], fila[2], fila[7])
            else:
                u = Cliente(fila[1], fila[2], fila[5], fila[6])
            u.id = fila[0]
            u.password_hash = fila[3]
            return u
        except oracledb.DatabaseError as error:
            logging.error("Oracle: %s", error)
            print("Error al consultar el usuario.")
            return None
        finally:
            c.cerrar()
