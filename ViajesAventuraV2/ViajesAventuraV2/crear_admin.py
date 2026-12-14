import logging
from getpass import getpass

from models.administrador import Administrador
from validaciones import nombreValido, emailValido, passwordValida

logging.basicConfig(filename="errores.log", level=logging.ERROR,
                    format="%(asctime)s | %(levelname)s | %(message)s", encoding="utf-8")

# Se ejecuta una vez para crear el primer administrador.
# Los administradores no se pueden registrar desde main.py: así nadie se da permisos de admin a sí mismo.
print("Crear administrador - Viajes Aventura")
nombre = input("Nombre: ").strip()
email = input("Email: ").strip().lower()
password = getpass("Contraseña (mínimo 8, con mayúscula, minúscula y número): ")
confirmacion = getpass("Repite la contraseña: ")

if not nombreValido(nombre):
    print("Nombre no válido.")
elif not emailValido(email):
    print("Email no válido.")
elif not passwordValida(password):
    print("Contraseña no válida: 8 a 72 caracteres, con mayúscula, minúscula y número.")
elif password != confirmacion:
    print("Las contraseñas no coinciden.")
else:
    admin = Administrador(nombre, email, 1)
    admin.establecer_password(password)
    if admin.registrar():
        print("Administrador creado correctamente.")
