from datetime import datetime

# Funciones que revisan lo que escribe el usuario antes de usarlo.
# Retornan True/False, o el dato ya convertido (o None si no sirve).

def noVacio(texto):
    return texto is not None and len(texto.strip()) > 0

def nombreValido(texto):
    # Letras, espacios, guion y punto (ej: "Torres del Paine", "San Pedro de Atacama"), 2 a 80 caracteres
    texto = texto.strip()
    if len(texto) < 2 or len(texto) > 80:
        return False
    for letra in texto:
        if not (letra.isalpha() or letra in " -.'"):
            return False
    return True

def textoValido(texto, maximo):
    # Para ubicación o nombre de paquete: no vacío, sin < > ; y con largo máximo
    texto = texto.strip()
    if len(texto) < 2 or len(texto) > maximo:
        return False
    for prohibido in "<>;":
        if prohibido in texto:
            return False
    return True

def emailValido(email):
    email = email.strip()
    if len(email) < 6 or len(email) > 120 or " " in email:
        return False
    # Debe tener exactamente una @, y un punto en la parte del dominio
    if email.count("@") != 1:
        return False
    usuario, dominio = email.split("@")
    return len(usuario) > 0 and "." in dominio and not dominio.startswith(".") and not dominio.endswith(".")

def passwordValida(password):
    # 8 a 72 caracteres (bcrypt usa máximo 72 bytes), con mayúscula, minúscula y número
    if len(password) < 8 or len(password.encode("utf-8")) > 72:
        return False
    tieneMayuscula = tieneMinuscula = tieneNumero = False
    for letra in password:
        if letra.isupper():
            tieneMayuscula = True
        elif letra.islower():
            tieneMinuscula = True
        elif letra.isdigit():
            tieneNumero = True
    return tieneMayuscula and tieneMinuscula and tieneNumero

def rutValido(rut):
    # Acepta 12.345.678-5 o 12345678-5. Revisa el dígito verificador con el algoritmo módulo 11.
    rut = rut.replace(".", "").replace(" ", "").upper()
    if "-" not in rut:
        return False
    cuerpo, dv = rut.split("-", 1)
    if not cuerpo.isdigit() or len(cuerpo) < 7 or len(cuerpo) > 8 or len(dv) != 1:
        return False
    suma = 0
    multiplicador = 2
    # Se recorre el número de derecha a izquierda multiplicando por 2, 3, 4, 5, 6, 7, 2, 3...
    for digito in reversed(cuerpo):
        suma = suma + int(digito) * multiplicador
        multiplicador = multiplicador + 1 if multiplicador < 7 else 2
    resto = 11 - (suma % 11)
    esperado = "0" if resto == 11 else "K" if resto == 10 else str(resto)
    return dv == esperado

def normalizarRut(rut):
    # Guarda siempre el RUT igual: sin puntos y con K mayúscula
    return rut.replace(".", "").replace(" ", "").upper()

def telefonoValido(telefono):
    # Celular chileno: 9 dígitos que empiezan con 9, con o sin +56
    t = telefono.replace(" ", "").replace("+56", "")
    return t.isdigit() and len(t) == 9 and t.startswith("9")

def montoValido(texto):
    try:
        monto = float(texto)
    except ValueError:
        return False
    return 0 < monto <= 100000000

def leerFecha(texto):
    # Convierte "dd-mm-aaaa" en un objeto date. Si el formato o la fecha no existe (31-02), retorna None.
    try:
        return datetime.strptime(texto.strip(), "%d-%m-%Y").date()
    except ValueError:
        return None

def idValido(texto):
    return texto.strip().isdigit() and int(texto) > 0
