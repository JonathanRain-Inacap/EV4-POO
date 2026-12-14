import bcrypt

# Hash de relleno: si el email no existe igual se ejecuta bcrypt,
# así el login tarda lo mismo y no se puede adivinar qué emails están registrados.
HASH_FALSO = bcrypt.hashpw(b"relleno-sin-uso", bcrypt.gensalt())

class Usuario:
    # Clase padre del diagrama UML. Cliente y Administrador heredan de ella.

    def __init__(self, nombre="", email="", rol=""):
        self.id = None
        self.nombre = nombre
        self.email = email
        self.password_hash = None
        self.rol = rol
        # Nadie parte autenticado
        self.autenticado = False

    def establecer_password(self, password):
        # bcrypt trabaja con bytes. gensalt() genera una sal distinta cada vez.
        hash_bytes = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
        # Se guarda como texto en Oracle (VARCHAR2)
        self.password_hash = hash_bytes.decode("utf-8")

    def autenticar(self, email, password):
        # Método del UML: busca el usuario por email y compara la clave con bcrypt.
        # Se importa aquí para evitar una importación circular entre models y database.
        from database.usuario_dao import UsuarioDAO
        encontrado = UsuarioDAO().buscar_por_email(email)
        if encontrado is None:
            bcrypt.checkpw(password.encode("utf-8"), HASH_FALSO)
            return None
        if bcrypt.checkpw(password.encode("utf-8"), encontrado.password_hash.encode("utf-8")):
            encontrado.autenticado = True
            return encontrado
        return None

    def registrar(self):
        # Método del UML: guarda el usuario en la base de datos (la clave ya va hasheada)
        from database.usuario_dao import UsuarioDAO
        if self.password_hash is None:
            return False
        return UsuarioDAO().insertar(self)

    def es_administrador(self):
        return self.rol == "ADMINISTRADOR"

    def __str__(self):
        return f"{self.nombre} <{self.email}> ({self.rol})"
