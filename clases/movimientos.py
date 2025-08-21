from datetime import datetime

class Movimiento:
    def __init__(self, usuario, libro):
        self.usuario = usuario
        self.libro = libro

class Prestamo(Movimiento):
    def __init__(self, usuario, libro, fecha_prestamo, devolucion_esperada):
        super().__init__(usuario, libro)
        self.tipo = "Préstamo"
        self.fecha_prestamo = fecha_prestamo
        self.devolucion_esperada = devolucion_esperada

    def dias_restantes(self):
        return (self.devolucion_esperada - datetime.now()).days

    def mostrar_info(self):
        return (
            f"Movimiento: {self.tipo}\n"
            f"Usuario: {self.usuario.nombre}\n"
            f"Libro: {self.libro.nombre}\n"
            f"Fecha de préstamo: {self.fecha_prestamo:%d/%m/%Y}\n"
            f"Días restantes: {self.dias_restantes()}"
        )

class Devolucion(Movimiento):
    # Mantengo el diseño original: recibe el préstamo
    def __init__(self, prestamo, fecha_devolucion):
        super().__init__(prestamo.usuario, prestamo.libro)
        self.tipo = "Devolución"
        self.prestamo = prestamo
        self.fecha_devolucion = fecha_devolucion

    def dias_prestados(self):
        return (self.fecha_devolucion - self.prestamo.fecha_prestamo).days

    def dias_retraso(self):
        retraso = (self.fecha_devolucion - self.prestamo.devolucion_esperada).days
        return retraso if retraso > 0 else 0