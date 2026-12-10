"""Programa principal: buscador de películas por consola.

Muestra un menú, pide los datos al usuario y coordina los módulos
omdb_api (consulta de datos) y vista (presentación en pantalla).
"""

import omdb_api
import vista

OPCION_BUSCAR = "1"
OPCION_SALIR = "0"
OPCIONES_MENU = [
    (OPCION_BUSCAR, "Buscar película"),
    (OPCION_SALIR, "Salir"),
]


def pedir_titulo():
    """Pide al usuario el título a buscar hasta recibir uno no vacío.

    Returns:
        El título ingresado, sin espacios en los extremos.
    """
    while True:
        titulo = input("Título de la película: ").strip()
        if titulo:
            return titulo
        vista.mostrar_error("El título no puede estar vacío.")


def pedir_anio():
    """Pide el año de estreno, que es opcional.

    Returns:
        El año como texto de cuatro dígitos, o None si el usuario
        lo omite.
    """
    while True:
        texto = input("Año de estreno (Enter para omitir): ").strip()
        if not texto:
            return None
        if texto.isdigit() and len(texto) == 4:
            return texto
        vista.mostrar_error("Ingresá un año de 4 dígitos, por ejemplo 1999.")


def elegir_pelicula(peliculas):
    """Pide al usuario que elija una película de la lista mostrada.

    Args:
        peliculas: Lista de resultados de omdb_api.buscar_peliculas.

    Returns:
        El diccionario de la película elegida, o None si el usuario
        decide volver al menú.
    """
    pregunta = (
        f"Elegí una película (1-{len(peliculas)}) "
        "o Enter para volver: "
    )
    while True:
        texto = input(pregunta).strip()
        if not texto:
            return None
        if texto.isdigit() and 1 <= int(texto) <= len(peliculas):
            return peliculas[int(texto) - 1]
        vista.mostrar_error("Opción inválida.")


def buscar_y_mostrar():
    """Ejecuta el flujo completo de búsqueda de una película.

    Pide título y año, muestra los resultados, deja elegir uno y
    muestra su ficha con las calificaciones.

    Raises:
        omdb_api.ErrorOmdb: Si falla alguna consulta a la API.
    """
    titulo = pedir_titulo()
    anio = pedir_anio()

    peliculas = omdb_api.buscar_peliculas(titulo, anio)
    if not peliculas:
        vista.mostrar_aviso("No se encontraron películas con esos datos.")
        return

    vista.mostrar_resultados(peliculas)
    elegida = elegir_pelicula(peliculas)
    if elegida is None:
        return

    ficha = omdb_api.obtener_pelicula(elegida["imdb_id"])
    vista.mostrar_ficha(ficha)


def main():
    """Ejecuta el menú principal hasta que el usuario decide salir."""
    while True:
        vista.mostrar_menu(OPCIONES_MENU)
        opcion = input("Elegí una opción: ").strip()

        if opcion == OPCION_SALIR:
            vista.mostrar_aviso("¡Hasta luego!")
            break

        if opcion == OPCION_BUSCAR:
            try:
                buscar_y_mostrar()
            except omdb_api.ErrorOmdb as error:
                vista.mostrar_error(str(error))
        else:
            vista.mostrar_error("Opción inválida.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        vista.mostrar_aviso("\nPrograma interrumpido. ¡Hasta luego!")