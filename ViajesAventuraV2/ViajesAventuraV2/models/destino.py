class Destino:

    def __init__(self, nombre="", ubicacion="", costo_base=0.0, disponible=True):
        self.id = None
        self.nombre = nombre
        self.ubicacion = ubicacion
        self.costo_base = costo_base
        self.disponible = disponible

    # Los 4 métodos del UML. Cada uno le pide el trabajo al DAO (la capa de base de datos).
    def crear(self):
        from database.destino_dao import DestinoDAO
        return DestinoDAO().insertar(self)

    def modificar(self):
        from database.destino_dao import DestinoDAO
        return DestinoDAO().actualizar(self)

    def eliminar(self):
        from database.destino_dao import DestinoDAO
        return DestinoDAO().eliminar(self.id)

    @staticmethod
    def listar():
        # staticmethod: se llama como Destino.listar(), no necesita un destino creado
        from database.destino_dao import DestinoDAO
        return DestinoDAO().listar()

    def __str__(self):
        estado = "Disponible" if self.disponible else "No disponible"
        return f"[{self.id}] {self.nombre} ({self.ubicacion}) | ${self.costo_base:,.0f} | {estado}"
