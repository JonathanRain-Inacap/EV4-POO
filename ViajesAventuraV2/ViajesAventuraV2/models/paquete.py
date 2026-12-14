from datetime import date

class Paquete:

    def __init__(self, nombre="", fecha_inicio=None, fecha_fin=None):
        self.id = None
        self.nombre = nombre
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.costo_total = 0.0
        # Lista de objetos Destino (relación "contiene" del UML)
        self.destinos = []

    def calcular_costo(self):
        # Método del UML: el costo del paquete es la suma de sus destinos
        total = 0
        for d in self.destinos:
            total = total + d.costo_base
        self.costo_total = round(total, 2)
        return self.costo_total

    def consultar_disponibilidad(self):
        # Está disponible si aún no empieza, tiene destinos y todos están disponibles
        if self.fecha_inicio is None or self.fecha_inicio < date.today():
            return False
        if len(self.destinos) == 0:
            return False
        for d in self.destinos:
            if not d.disponible:
                return False
        return True

    def dias(self):
        # (fecha_fin - fecha_inicio) da un timedelta; .days son los días. +1 para contar ambos extremos.
        return (self.fecha_fin - self.fecha_inicio).days + 1

    # Métodos agregados para el caso de uso "Gestionar Paquetes (CRUD)"
    def guardar(self):
        from database.paquete_dao import PaqueteDAO
        self.calcular_costo()
        return PaqueteDAO().insertar(self)

    def modificar(self):
        from database.paquete_dao import PaqueteDAO
        self.calcular_costo()
        return PaqueteDAO().actualizar(self)

    def eliminar(self):
        from database.paquete_dao import PaqueteDAO
        return PaqueteDAO().eliminar(self.id)

    @staticmethod
    def listar():
        from database.paquete_dao import PaqueteDAO
        return PaqueteDAO().listar()

    def __str__(self):
        disp = "Disponible" if self.consultar_disponibilidad() else "No disponible"
        nombres = ", ".join(d.nombre for d in self.destinos)
        return (f"[{self.id}] {self.nombre} | {self.fecha_inicio:%d-%m-%Y} al {self.fecha_fin:%d-%m-%Y} ({self.dias()} días)\n"
                f"     Destinos: {nombres} | Costo: ${self.costo_total:,.0f} | {disp}")
