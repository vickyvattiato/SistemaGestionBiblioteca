class Usuario:
    def __init__(self, nombre, telefono, direccion):
        self.nombre = nombre
        self.telefono = telefono
        self.direccion = direccion

    def actualizar_informacion(self, telefono, direccion):
        self.telefono = telefono
        self.direccion = direccion

    def mostrar_informacion(self):
        return (
            f"Nombre: {self.nombre}\n"
            f"Teléfono: {self.telefono}\n"
            f"Dirección: {self.direccion}\n"
                    )