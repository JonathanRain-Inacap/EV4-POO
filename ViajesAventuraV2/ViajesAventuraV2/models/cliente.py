from models.usuario import Usuario

class Cliente(Usuario):
    # Hereda nombre, email, password_hash, rol, autenticar() y registrar() de Usuario

    def __init__(self, nombre="", email="", rut="", telefono=""):
        # super() llama al constructor de Usuario con el rol ya definido
        super().__init__(nombre, email, "CLIENTE")
        self.rut = rut
        self.telefono = telefono

    def ver_historial(self):
        # Método del UML: lista las reservas de este cliente
        from database.reserva_dao import ReservaDAO
        return ReservaDAO().listar_por_cliente(self.id)
