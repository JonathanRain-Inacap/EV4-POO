from datetime import date

class Reserva:

    def __init__(self, cliente=None, paquete=None):
        self.id = None
        self.cliente = cliente      # objeto Cliente (relación "realiza")
        self.paquete = paquete      # objeto Paquete (relación "pertenece a")
        self.fecha_reserva = None
        self.estado = ""
        self.monto_total = 0.0

    def crear_reserva(self):
        # Prepara la reserva: solo si el paquete está disponible
        if self.paquete is None or not self.paquete.consultar_disponibilidad():
            return False
        self.fecha_reserva = date.today()
        self.estado = "CONFIRMADA"
        self.monto_total = self.paquete.calcular_costo()
        return True

    def guardar_en_bd(self):
        from database.reserva_dao import ReservaDAO
        return ReservaDAO().insertar(self)

    def cancelar(self):
        # No se borra: se cambia el estado para mantener el historial
        if self.estado == "CANCELADA":
            return False
        from database.reserva_dao import ReservaDAO
        if ReservaDAO().cambiar_estado(self.id, self.cliente.id, "CANCELADA"):
            self.estado = "CANCELADA"
            return True
        return False

    def __str__(self):
        nombre = self.paquete.nombre if self.paquete else "-"
        return f"[{self.id}] {self.fecha_reserva:%d-%m-%Y} | {nombre} | ${self.monto_total:,.0f} | {self.estado}"
