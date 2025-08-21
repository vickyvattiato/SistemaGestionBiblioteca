from datetime import datetime 

# Importar Clases
from clases.libros import Libro
from clases.movimientos import Devolucion, Prestamo
from clases.usuarios import Usuario

# Para conectar y crear la Base de Datos(BD):
import sqlite3
from pathlib import Path

from tabulate import tabulate


DB_PATH = "db/biblioteca.db" # La BD se guarda en la carpeta db y el archivo se llama biblioteca.db

def conectar_db(): # función que abre la conexión a la BD y devuelve un cursor listo para usar.
    Path("db").mkdir(parents=True, exist_ok=True) # .mkdir crea la carpeta si no existe. 
                                                  # parents=True → si faltan carpetas intermedias, las crea también.
                                                  # exist_ok=True → no da error si la carpeta ya existe.
    conexion = sqlite3.connect(DB_PATH) # conexión con el archivo de BD.
    conexion.execute("PRAGMA foreign_keys = ON;") # foreign_keys = ON activa las llaves foráneas (relaciones entre tablas).
                                                  # PRAGMA sirve para configurar o consultar opciones internas de la base de datos.
    cursor = conexion.cursor() # crea cur, que es el cursor de la base de datos (permite enviar órdenes SQL (consultas, inserciones, actualizaciones) a la base)
    return conexion, cursor


def registrar_libro():
    nombre = input('Ingrese el nombre del libro: ').strip()
    autor = input('Ingrese el autor del libro: ').strip()
    editorial = input('Ingrese la editorial del libro: ').strip()
    genero = input('Ingrese el género del libro: ').strip()
    ubicacion = 'Biblioteca'
    

    # Guardar en la base de datos
    con, cur = conectar_db()
        # con execute le decís al cursor que ejecute una sentencia SQL
    cur.execute("""    
        INSERT INTO libros (titulo, autor, editorial, genero, ubicacion)
        VALUES (?, ?, ?, ?, ?)
    """, (nombre, autor, editorial, genero, ubicacion))

    # Recuperar el ID que SQLite generó automáticamente
    libro_id = cur.lastrowid
    con.commit()
    con.close()

    libro = Libro(libro_id, nombre, autor, editorial, genero, ubicacion) # Creo la instancia

    print(f"Libro registrado con ID: {libro_id}")  # Mostrar ID al usuario

    return libro

def registrar_usuario():
    nombre = input('Ingrese el nombre del usuario: ').strip()
    telefono = input('Ingrese el teléfono del usuario: ').strip()
    direccion = input('Ingrese la dirección del usuario: ').strip()
    usuario = Usuario(nombre, telefono, direccion)

    # Guardar en la BD
    con, cur = conectar_db()
    cur.execute("""
        INSERT INTO usuarios (nombre, telefono, direccion)
        VALUES (?, ?, ?)
    """, (usuario.nombre, usuario.telefono, usuario.direccion))
    con.commit() # commit es para confirmar los cambios
    con.close() # close cierra la conexión a la BD.

    return usuario

# PRÉSTAMO

def registrar_prestamo():
    usuario_nombre = input('Ingrese el nombre del usuario que toma prestado: ').strip()
    libro_titulo = input('Ingrese el nombre del libro que toma prestado: ').strip()

    # Fechas
    try:
        fecha_prestamo = datetime.strptime(input('Ingrese la fecha del préstamo (dd/mm/yyyy): '), '%d/%m/%Y')
        devolucion_esperada = datetime.strptime(input('Ingrese la fecha de la devolución esperada (dd/mm/yyyy): '), '%d/%m/%Y')
    except ValueError:
        print("Formato de fecha inválido. Use dd/mm/yyyy.")
        return

    con, cur = conectar_db()

    # Buscar usuario
    cur.execute("SELECT id, nombre, telefono, direccion FROM usuarios WHERE nombre = ?", (usuario_nombre,))
        # SELECT significa traer datos
        # WHERE nombre = ? solo traerá el registro cuyo título sea igual al valor ingresado.
    u = cur.fetchone() # fetchone se usa después de un SELECT.
                       # Trae un solo registro de la consulta. ( fetchall trae todos los que cumplen)
                       # Si hay más resultados, solo devuelve el primero.
                       # Retorna una tupla con los valores de las columnas.
    if not u:
        print("Usuario no encontrado. Primero registre al usuario.")
        con.close()
        return
    usuario_id, u_nombre, u_tel, u_dir = u
    usuario_obj = Usuario(u_nombre, u_tel, u_dir) # Se crea una instancia de la clase Usuario con los datos de u


    # Buscar libro
    cur.execute("""
    SELECT id, titulo, autor, editorial, genero, ubicacion
    FROM libros WHERE titulo = ?
    """, (libro_titulo,))   
    lib = cur.fetchone()    
    if not lib:
        print("Libro no encontrado. Primero registre el libro.")
        con.close()
        return

    libro_id, l_titulo, l_autor, l_editorial, l_genero, l_ubicacion = lib

    # Actualizar ubicación en la BD
    if l_ubicacion == 'Biblioteca':
        nueva_ubicacion = f'Prestado a {u_nombre}'
        cur.execute("""
        UPDATE libros SET ubicacion = ? WHERE id = ?
        """, (nueva_ubicacion, libro_id))
        # Crear objeto Libro con la ubicación actualizada
        libro_obj = Libro(libro_id, l_titulo, l_autor, l_editorial, l_genero, nueva_ubicacion)

        # Insertar préstamo
        cur.execute("""
            INSERT INTO prestamos (usuario_id, libro_id, fecha_prestamo, fecha_devolucion_esperada)
            VALUES (?, ?, ?, ?)
        """, (
            usuario_id,
            libro_id,
            fecha_prestamo.strftime('%Y-%m-%d'),       # formato ISO para BD
            devolucion_esperada.strftime('%Y-%m-%d'),  # formato ISO para BD
        ))

        con.commit()
        con.close()

        prestamo = Prestamo(usuario_obj, libro_obj, fecha_prestamo, devolucion_esperada)
        return prestamo
    else:
        print('El libro ya fue prestado a otra persona')
        return

# DEVOLUCIÓN

def registrar_devolucion():
    usuario_nombre = input('Ingrese el nombre del usuario que devuelve: ').strip()
    libro_titulo = input('Ingrese el nombre del libro que devuelve: ').strip()

    try:
        fecha_devolucion = datetime.strptime(input('Ingrese la fecha de la devolución (dd/mm/yyyy): '), '%d/%m/%Y')
    except ValueError:
        print("Formato de fecha inválido. Use dd/mm/yyyy.")
        return

    con, cur = conectar_db()

    # Buscar usuario
    cur.execute("SELECT id, nombre, telefono, direccion FROM usuarios WHERE nombre = ?", (usuario_nombre,))
    u = cur.fetchone()
    if not u:
        print("Usuario no encontrado. Primero registre al usuario.")
        con.close()
        return
    usuario_id, u_nombre, u_tel, u_dir = u
    usuario_obj = Usuario(u_nombre, u_tel, u_dir)

    # Buscar libro
    cur.execute("SELECT id, titulo, autor, editorial, genero, ubicacion FROM libros WHERE titulo = ?", (libro_titulo,))
    lib = cur.fetchone()
    if not lib:
        print("Libro no encontrado. Primero registre el libro.")
        con.close()
        return
    libro_id, l_titulo, l_autor, l_editorial, l_genero, l_ubicacion = lib
    libro_obj = Libro(libro_id, l_titulo, l_autor, l_editorial, l_genero, l_ubicacion)

    # Buscar préstamo pendiente
    cur.execute("""
        SELECT id, fecha_prestamo, fecha_devolucion_esperada
        FROM prestamos
        WHERE usuario_id = ? AND libro_id = ? AND fecha_devolucion_real IS NULL
        ORDER BY fecha_prestamo DESC
        LIMIT 1;
    """, (usuario_id, libro_id))
    p = cur.fetchone()
    if not p:
        print("No se encontró un préstamo pendiente para este libro y usuario.")
        con.close()
        return

    prestamo_id, f_prestamo, f_dev_esp = p

    # Actualizar ubicación del libro
    cur.execute("UPDATE libros SET ubicacion = ? WHERE id = ?", ('Biblioteca', libro_id))

    # Guardar fecha de devolución real
    cur.execute("""
        UPDATE prestamos
        SET fecha_devolucion_real = ?
        WHERE id = ?
    """, (fecha_devolucion.strftime('%Y-%m-%d'), prestamo_id))

    if cur.rowcount != 1:
        print("⚠️ No se actualizó la fecha de devolución. Verifique el ID del préstamo.")
    else:
        print("Devolución registrada correctamente.")

    con.commit()
    con.close()

    # Reconstruir objeto Prestamo y Devolucion
    fecha_prestamo_dt = datetime.strptime(f_prestamo, '%Y-%m-%d')
    devolucion_esperada_dt = datetime.strptime(f_dev_esp, '%Y-%m-%d')
    prestamo_obj = Prestamo(usuario_obj, libro_obj, fecha_prestamo_dt, devolucion_esperada_dt)
    devolucion = Devolucion(prestamo_obj, fecha_devolucion)
    return devolucion

def mostrar_menu():
    print('---SISTEMA DE GESTIÓN BIBLIOTECA---')
    print('1- Registrar un libro')
    print('2- Registrar un usuario')
    print('3- Registrar un préstamo')
    print('4- Registrar una devolución')
    print('5- Consultar ubicación de un libro')
    print('6- Mostrar información de un usuario')
    print('7- Mostrar información de un libro')
    print('8- Mostrar inventario completo')
    print('9- Mostrar lista de usuarios')
    print('10- Mostrar historial de movimientos (Préstamos/Devoluciones)')

def main():
    while True:
        print(">>> EJECUTANDO VERSIÓN ACTUAL DEL CÓDIGO <<<")
        mostrar_menu()
        opcion = input('Elija el número de la acción: ').strip()
        if opcion == '1':
            libro = registrar_libro()
            if libro:
                print('El libro fue agregado correctamente.')

        elif opcion == '2':
            usuario = registrar_usuario()
            if usuario:
                print('El usuario fue agregado correctamente.')

        elif opcion == '3':
            prestamo = registrar_prestamo()
            if prestamo:
                print(
                    f'{prestamo.usuario.nombre} se ha llevado'
                    f" el libro '{prestamo.libro.nombre}' el {prestamo.fecha_prestamo:%d/%m/%Y} "
                    f"y debe devolverlo para el {prestamo.devolucion_esperada:%d/%m/%Y}."
                )
            else:
                print("No se pudo registrar el préstamo.")

        elif opcion == '4':
            devolucion = registrar_devolucion()
            if devolucion:
                print(
                    f"Devolución registrada: {devolucion.usuario.nombre} tuvo "
                    f"el libro {devolucion.libro.nombre} "
                    f"durante {devolucion.dias_prestados()} días"
                    f' con un restraso de {devolucion.dias_retraso()} días'
                )
            else:
                print("No se pudo registrar la devolución.")

           
        elif opcion == '5':

            con, cur = conectar_db()

            libro_buscado = input('Ingrese el nombre del libro que busca: ').strip()
            cur.execute("SELECT id, titulo, autor, editorial, genero, ubicacion FROM libros WHERE titulo = ?", (libro_buscado,))
            lib = cur.fetchone()
            if not lib:
                print("Libro no encontrado. Primero registre el libro.")
                con.close()
                return
            else:
                ubicacion = lib[5] # columna ubicacion en DB
                print(f'El libro se encuentra en {ubicacion}')

        elif opcion == '6':
            con, cur = conectar_db()

            usuario_buscado = input('Ingrese el nombre del usuario que busca: ').strip()
            cur.execute("SELECT id, nombre, telefono, direccion FROM usuarios WHERE nombre = ?", (usuario_buscado,))
            u = cur.fetchone()
            if not u:
                print("Usuario no encontrado. Primero registre el libro.")
                con.close()
                return
            else:
                # u = (id, nombre, telefono, direccion)
                usuario_obj = Usuario(u[1], u[2], u[3])  # el id no está en la clase, así que lo ignoro
                print("\nInformación del usuario:")
                print(usuario_obj.mostrar_informacion())
                con.close()
        elif opcion == '7':
            con, cur = conectar_db()

            libro_buscado = input('Ingrese el nombre del libro que busca: ').strip()
            cur.execute("SELECT id, titulo, autor, editorial, genero, ubicacion FROM libros WHERE titulo = ?", (libro_buscado,))
            lib = cur.fetchone()
            if not lib:
                print("Libro no encontrado. Primero registre el libro.")
                con.close()
                return
            else:
                libro_obj = Libro(lib[0], lib[1], lib[2], lib[3], lib[4], lib[5])
                print("\nInformación del libro:")
                print(libro_obj.mostrar_informacion())
                con.close()
        
        elif opcion == '8':
            con, cur = conectar_db()

            # Traigo todos los libros de la BD
            cur.execute("SELECT id, titulo, autor, editorial, genero, ubicacion FROM libros")
            libros = cur.fetchall() # Traigo todos los libros

            if not libros:
                print("No hay libros registrados en el inventario.")
            else:
                # Cabeceras de la tabla
                headers = ["ID", "Título", "Autor", "Editorial", "Género", "Ubicación"]
        
                # Mostramos usando tabulate
                print(tabulate(libros, headers=headers, tablefmt="grid"))
            con.close()
           
        elif opcion == '9':
            con, cur = conectar_db()

            # Traigo todos los usuarios de la BD
            cur.execute("SELECT id, nombre, telefono, direccion FROM usuarios")
            usuarios = cur.fetchall() # Traigo todos los usuarios

            if not usuarios:
                print("No hay usuarios registrados en el inventario.")
            else:
                # Cabeceras de la tabla
                headers = ["ID", "Nombre", "Teléfono", "Dirección"]
        
                # Mostramos usando tabulate
                print(tabulate(usuarios, headers=headers, tablefmt="grid"))
            con.close()
           
        elif opcion == '10':
            con, cur = conectar_db()

            cur.execute("""
                SELECT p.id, u.nombre, l.titulo, p.fecha_prestamo, p.fecha_devolucion_esperada, p.fecha_devolucion_real
                FROM prestamos p
                JOIN usuarios u ON p.usuario_id = u.id
                JOIN libros l ON p.libro_id = l.id
                ORDER BY p.fecha_prestamo DESC
            """)
            movimientos = cur.fetchall()
            if not movimientos:
                print("No hay movimientos registrados.")
            else:
                tabla = []
                for m in movimientos:
                    prestamo_id, usuario_nombre, libro_titulo, f_prestamo, f_dev_esp, f_dev_real = m
                    usuario = Usuario(usuario_nombre, '', '')
                    libro = Libro(0, libro_titulo, '', '', '', '')

                    fecha_prestamo_dt = datetime.strptime(f_prestamo, '%Y-%m-%d')
                    fecha_dev_esp_dt = datetime.strptime(f_dev_esp, '%Y-%m-%d')
                    prestamo_obj = Prestamo(usuario, libro, fecha_prestamo_dt, fecha_dev_esp_dt)

                    f_dev_real = f_dev_real if f_dev_real else None
                    
                    if f_dev_real and f_dev_real.strip():
                        fecha_dev_real_dt = datetime.strptime(f_dev_real, '%Y-%m-%d')
                        devolucion_obj = Devolucion(prestamo_obj, fecha_dev_real_dt)
                        tabla.append([
                            "DEVOLUCIÓN",
                            usuario_nombre,
                            libro_titulo,
                            f_prestamo,
                            f_dev_esp,
                            f_dev_real,
                            devolucion_obj.dias_prestados(),
                            devolucion_obj.dias_retraso()
                        ])
                    else:
                        tabla.append([
                            "PRÉSTAMO",
                            usuario_nombre,
                            libro_titulo,
                            f_prestamo,
                            f_dev_esp,
                            "-",  # fecha de devolución real vacía
                            "-",  # días prestado
                            prestamo_obj.dias_restantes()
                        ])

            headers = ["Tipo", "Usuario", "Libro", "Fecha Préstamo", "Fecha Dev. Esperada", "Fecha Dev. Real", "Días Prestado", "Retraso/Días Restantes"]
            print(tabulate(tabla, headers=headers, tablefmt="fancy_grid"))
            con.close()

        else:
            print("Opción no implementada o inválida.")

        seguir = input('Si desea realizar otra acción, ingrese SEGUIR. Otra tecla para salir: ').strip().upper()
        if seguir != 'SEGUIR':
            break

if __name__ == '__main__':
    main()