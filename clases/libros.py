class Libro:
    def __init__(self, id, nombre, autor, editorial, genero, ubicacion='Biblioteca'):
        self.id = id    
        self.nombre = nombre
        self.autor = autor
        self.editorial = editorial
        self.genero = genero
        self.ubicacion = ubicacion  

    def mostrar_informacion(self):
        return (
            f"Nombre: {self.nombre}\n"
            f"Autor: {self.autor}\n"
            f"Editorial: {self.editorial}\n"
            f"Género: {self.genero}\n"
            f"Ubicación: {self.ubicacion}\n"
        )
