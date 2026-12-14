from models.usuario import Usuario

class Administrador(Usuario):

    def __init__(self, nombre="", email="", nivel_acceso=1):
        super().__init__(nombre, email, "ADMINISTRADOR")
        self.nivel_acceso = nivel_acceso
