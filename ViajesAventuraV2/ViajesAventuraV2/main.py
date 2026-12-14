import logging
from datetime import date
from getpass import getpass

from database.conexion_bd import ConexionBD
from models.usuario import Usuario
from models.cliente import Cliente
from models.destino import Destino
from models.paquete import Paquete
from models.reserva import Reserva
from validaciones import (noVacio, nombreValido, textoValido, emailValido, passwordValida, rutValido,
                          normalizarRut, telefonoValido, montoValido, leerFecha, idValido)

# Errores técnicos a errores.log; el usuario solo ve mensajes simples
logging.basicConfig(filename="errores.log", level=logging.ERROR,
                    format="%(asctime)s | %(levelname)s | %(message)s", encoding="utf-8")

MAX_INTENTOS = 3


# ======================= ACCESO =======================

def registrarCliente():
    print("--- Registro de cliente ---")
    nombre = input("Nombre completo: ").strip()
    email = input("Email: ").strip().lower()
    rut = input("RUT (ej: 12345678-5): ").strip()
    telefono = input("Teléfono celular (ej: 912345678): ").strip()
    password = getpass("Contraseña (mínimo 8, con mayúscula, minúscula y número): ")
    confirmacion = getpass("Repite la contraseña: ")

    # Se valida todo antes de tocar la base de datos
    if not nombreValido(nombre):
        print("Nombre no válido: solo letras y espacios, entre 2 y 80 caracteres.")
    elif not emailValido(email):
        print("Email no válido.")
    elif not rutValido(rut):
        print("RUT no válido (revisa el dígito verificador).")
    elif not telefonoValido(telefono):
        print("Teléfono no válido: 9 dígitos que empiecen con 9.")
    elif not passwordValida(password):
        print("Contraseña no válida: 8 a 72 caracteres, con mayúscula, minúscula y número.")
    elif password != confirmacion:
        print("Las contraseñas no coinciden.")
    else:
        cliente = Cliente(nombre, email, normalizarRut(rut), telefono.replace(" ", "").replace("+56", ""))
        cliente.establecer_password(password)
        if cliente.registrar():
            print("Registro exitoso. Ya puedes iniciar sesión.")
    print("===========================================")


def iniciarSesion():
    for intento in range(1, MAX_INTENTOS + 1):
        print(f"--- Inicio de sesión (intento {intento} de {MAX_INTENTOS}) ---")
        email = input("Email: ").strip().lower()
        password = getpass("Contraseña: ")
        if not noVacio(email) or not noVacio(password):
            print("El email y la contraseña no pueden estar vacíos.")
            print("===========================================")
            continue
        usuario = Usuario().autenticar(email, password)
        if usuario is not None:
            print(f"Bienvenido/a, {usuario.nombre}")
            return usuario
        # Mismo mensaje si el email no existe o la clave está mal
        print("Email o contraseña incorrectos.")
    print("Se agotaron los intentos.")
    return None


# ======================= AYUDAS =======================

def pedirId(texto):
    valor = input(texto).strip()
    if not idValido(valor):
        print("El ID debe ser un número entero positivo.")
        return None
    return int(valor)

def buscarPorId(lista, id_buscado):
    # Recorre la lista y retorna el objeto con ese id, o None
    for obj in lista:
        if obj.id == id_buscado:
            return obj
    return None

def mostrarDestinos():
    destinos = Destino.listar()
    if len(destinos) == 0:
        print("No hay destinos registrados.")
    for d in destinos:
        print(d)
    return destinos

def mostrarPaquetes(soloDisponibles=False):
    paquetes = Paquete.listar()
    if soloDisponibles:
        # List comprehension: filtra la lista dejando solo los disponibles
        paquetes = [p for p in paquetes if p.consultar_disponibilidad()]
    if len(paquetes) == 0:
        print("No hay paquetes para mostrar.")
    for p in paquetes:
        print(p)
    return paquetes

def pedirDatosDestino(actual=None):
    # Si se está modificando (actual no es None), Enter deja el valor anterior
    sufijo = " (Enter = mantener)" if actual else ""
    nombre = input(f"Nombre del destino{sufijo}: ").strip() or (actual.nombre if actual else "")
    ubicacion = input(f"Ubicación (ciudad, país){sufijo}: ").strip() or (actual.ubicacion if actual else "")
    costo = input(f"Costo base en CLP{sufijo}: ").strip() or (str(actual.costo_base) if actual else "")
    disp = input(f"¿Disponible? (s/n){sufijo}: ").strip().lower() or ("s" if (actual is None or actual.disponible) else "n")
    if not textoValido(nombre, 80):
        print("Nombre no válido.")
        return None
    if not textoValido(ubicacion, 120):
        print("Ubicación no válida.")
        return None
    if not montoValido(costo):
        print("El costo debe ser un número mayor que 0.")
        return None
    if disp not in ("s", "n"):
        print("Responde s o n.")
        return None
    return Destino(nombre, ubicacion, float(costo), disp == "s")

def pedirDatosPaquete(actual=None):
    sufijo = " (Enter = mantener)" if actual else ""
    nombre = input(f"Nombre del paquete{sufijo}: ").strip() or (actual.nombre if actual else "")
    txt_ini = input(f"Fecha de inicio dd-mm-aaaa{sufijo}: ").strip()
    txt_fin = input(f"Fecha de término dd-mm-aaaa{sufijo}: ").strip()
    inicio = leerFecha(txt_ini) if txt_ini else (actual.fecha_inicio if actual else None)
    fin = leerFecha(txt_fin) if txt_fin else (actual.fecha_fin if actual else None)
    if not textoValido(nombre, 100):
        print("Nombre no válido.")
        return None
    if inicio is None or fin is None:
        print("Fecha no válida: usa el formato dd-mm-aaaa con una fecha real.")
        return None
    if fin < inicio:
        print("La fecha de término no puede ser anterior a la de inicio.")
        return None
    # Un paquete nuevo no puede empezar en el pasado. Al modificar, se permite mantener la fecha que ya tenía.
    if inicio < date.today() and (actual is None or inicio != actual.fecha_inicio):
        print("La fecha de inicio no puede ser anterior a hoy.")
        return None

    print("Destinos disponibles:")
    destinos = [d for d in Destino.listar() if d.disponible]
    for d in destinos:
        print(d)
    ids = input("IDs de los destinos separados por coma (ej: 1,3,4): ").strip()
    elegidos = []
    for parte in ids.split(","):
        if not idValido(parte):
            print(f"'{parte.strip()}' no es un ID válido.")
            return None
        d = buscarPorId(destinos, int(parte))
        if d is None:
            print(f"El destino {parte.strip()} no existe o no está disponible.")
            return None
        if d not in elegidos:
            elegidos.append(d)

    p = Paquete(nombre, inicio, fin)
    p.destinos = elegidos
    return p


# ======================= MENÚ ADMINISTRADOR =======================

def menuAdministrador(admin):
    while True:
        print("===== MENÚ ADMINISTRADOR =====")
        print("1. Listar destinos")
        print("2. Registrar destino")
        print("3. Modificar destino")
        print("4. Eliminar destino")
        print("5. Listar paquetes")
        print("6. Crear paquete")
        print("7. Modificar paquete")
        print("8. Eliminar paquete")
        print("0. Cerrar sesión")
        opcion = input("Opción: ").strip()
        print("===========================================")
        try:
            if opcion == "1":
                mostrarDestinos()
            elif opcion == "2":
                d = pedirDatosDestino()
                if d and d.crear():
                    print("Destino registrado.")
            elif opcion == "3":
                destinos = mostrarDestinos()
                id_d = pedirId("ID del destino a modificar: ")
                actual = buscarPorId(destinos, id_d) if id_d else None
                if id_d and actual is None:
                    print("No existe un destino con ese ID.")
                elif actual:
                    nuevo = pedirDatosDestino(actual)
                    if nuevo:
                        nuevo.id = actual.id
                        if nuevo.modificar():
                            print("Destino modificado. Los paquetes que lo incluyen se recalcularon.")
            elif opcion == "4":
                mostrarDestinos()
                id_d = pedirId("ID del destino a eliminar: ")
                if id_d and input("¿Seguro? (s/n): ").strip().lower() == "s":
                    d = Destino()
                    d.id = id_d
                    if d.eliminar():
                        print("Destino eliminado.")
            elif opcion == "5":
                mostrarPaquetes()
            elif opcion == "6":
                p = pedirDatosPaquete()
                if p and p.guardar():
                    print(f"Paquete creado con ID {p.id}. Costo total: ${p.costo_total:,.0f}")
            elif opcion == "7":
                paquetes = mostrarPaquetes()
                id_p = pedirId("ID del paquete a modificar: ")
                actual = buscarPorId(paquetes, id_p) if id_p else None
                if id_p and actual is None:
                    print("No existe un paquete con ese ID.")
                elif actual:
                    nuevo = pedirDatosPaquete(actual)
                    if nuevo:
                        nuevo.id = actual.id
                        if nuevo.modificar():
                            print(f"Paquete modificado. Nuevo costo: ${nuevo.costo_total:,.0f}")
            elif opcion == "8":
                mostrarPaquetes()
                id_p = pedirId("ID del paquete a eliminar: ")
                if id_p and input("¿Seguro? (s/n): ").strip().lower() == "s":
                    p = Paquete()
                    p.id = id_p
                    if p.eliminar():
                        print("Paquete eliminado.")
            elif opcion == "0":
                break
            else:
                print("Opción no válida.")
        except Exception as error:
            logging.error("Error inesperado (admin): %r", error)
            print("Ocurrió un error inesperado. Vuelve a intentarlo.")


# ======================= MENÚ CLIENTE =======================

def menuCliente(cliente):
    while True:
        print("===== MENÚ CLIENTE =====")
        print("1. Ver paquetes disponibles")
        print("2. Reservar un paquete")
        print("3. Ver mi historial de reservas")
        print("4. Cancelar una reserva")
        print("0. Cerrar sesión")
        opcion = input("Opción: ").strip()
        print("===========================================")
        try:
            if opcion == "1":
                mostrarPaquetes(soloDisponibles=True)
            elif opcion == "2":
                paquetes = mostrarPaquetes(soloDisponibles=True)
                if paquetes:
                    id_p = pedirId("ID del paquete a reservar: ")
                    paquete = buscarPorId(paquetes, id_p) if id_p else None
                    if id_p and paquete is None:
                        print("Ese paquete no existe o no está disponible.")
                    elif paquete:
                        reserva = Reserva(cliente, paquete)
                        if reserva.crear_reserva():
                            print(f"Total a pagar: ${reserva.monto_total:,.0f}")
                            if input("¿Confirmar reserva? (s/n): ").strip().lower() == "s":
                                if reserva.guardar_en_bd():
                                    print("Reserva confirmada.")
                            else:
                                print("Reserva no realizada.")
                        else:
                            print("El paquete ya no está disponible.")
            elif opcion == "3":
                reservas = cliente.ver_historial()
                if len(reservas) == 0:
                    print("Aún no tienes reservas.")
                for r in reservas:
                    print(r)
            elif opcion == "4":
                reservas = [r for r in cliente.ver_historial() if r.estado == "CONFIRMADA"]
                if len(reservas) == 0:
                    print("No tienes reservas confirmadas para cancelar.")
                else:
                    for r in reservas:
                        print(r)
                    id_r = pedirId("ID de la reserva a cancelar: ")
                    reserva = buscarPorId(reservas, id_r) if id_r else None
                    if id_r and reserva is None:
                        print("Esa reserva no existe o no es tuya.")
                    elif reserva:
                        reserva.cliente = cliente
                        if reserva.cancelar():
                            print("Reserva cancelada.")
            elif opcion == "0":
                break
            else:
                print("Opción no válida.")
        except Exception as error:
            logging.error("Error inesperado (cliente): %r", error)
            print("Ocurrió un error inesperado. Vuelve a intentarlo.")


# ======================= PROGRAMA PRINCIPAL =======================

print("===========================================")
print("   VIAJES AVENTURA - Sistema de reservas")
print("===========================================")

# Sin base de datos no se puede registrar ni iniciar sesión
prueba = ConexionBD()
hayBD = prueba.conexion is not None
prueba.cerrar()

if not hayBD:
    print("El sistema no puede iniciar sin la base de datos.")
else:
    while True:
        print("1. Iniciar sesión")
        print("2. Registrarse como cliente")
        print("0. Salir")
        opcion = input("Opción: ").strip()
        print("===========================================")
        if opcion == "1":
            usuario = iniciarSesion()
            # El menú depende del rol guardado en la BD, no de lo que elija el usuario
            if usuario is not None and usuario.autenticado:
                if usuario.es_administrador():
                    menuAdministrador(usuario)
                else:
                    menuCliente(usuario)
        elif opcion == "2":
            registrarCliente()
        elif opcion == "0":
            break
        else:
            print("Opción no válida.")

print("Hasta pronto.")
