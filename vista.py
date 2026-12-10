"""Presentación de resultados por consola.

Este módulo se encarga únicamente de mostrar información al usuario
usando la librería rich. No consulta la API ni guarda datos.
"""

from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table

TEXTO_SIN_DATOS = "Sin datos"

ETIQUETAS_FICHA = {
    "anio": "Año",
    "clasificacion": "Clasificación",
    "duracion": "Duración",
    "generos": "Género",
    "director": "Director",
    "actores": "Elenco",
    "premios": "Premios",
}

consola = Console()


def _texto(valor):
    """Prepara un valor para mostrarlo en pantalla.

    Escapa los corchetes para que rich no los interprete como formato,
    ya que algunos títulos los incluyen (por ejemplo "[REC]").

    Args:
        valor: Dato a mostrar, o None si no está disponible.

    Returns:
        Texto seguro para rich, o TEXTO_SIN_DATOS si el valor es None.
    """
    if valor is None:
        return TEXTO_SIN_DATOS
    return escape(str(valor))


def _armar_texto_ficha(pelicula):
    """Arma el texto de la ficha de una película con formato rich.

    Args:
        pelicula: Diccionario simplificado de omdb_api.obtener_pelicula.

    Returns:
        Texto con una línea por dato y la sinopsis al final.
    """
    lineas = [
        f"[bold]{etiqueta}:[/bold] {_texto(pelicula[clave])}"
        for clave, etiqueta in ETIQUETAS_FICHA.items()
    ]
    lineas.append(f"\n[bold]Sinopsis:[/bold] {_texto(pelicula['sinopsis'])}")
    return "\n".join(lineas)


def _armar_tabla_calificaciones(calificaciones):
    """Arma la tabla con las calificaciones de cada fuente.

    Args:
        calificaciones: Diccionario {fuente: valor}; el valor es None
            si la fuente no informa calificación.

    Returns:
        Objeto Table de rich listo para imprimir.
    """
    tabla = Table(title="Calificaciones")
    tabla.add_column("Fuente", style="bold")
    tabla.add_column("Valor", justify="right", style="green")
    for fuente, valor in calificaciones.items():
        tabla.add_row(_texto(fuente), _texto(valor))
    return tabla


def mostrar_resultados(peliculas):
    """Muestra una tabla numerada con los resultados de una búsqueda.

    Args:
        peliculas: Lista de diccionarios con "titulo" y "anio", como la
            devuelve omdb_api.buscar_peliculas.
    """
    tabla = Table(title="Resultados de la búsqueda")
    tabla.add_column("N°", justify="right", style="cyan")
    tabla.add_column("Título", style="bold")
    tabla.add_column("Año", justify="center")
    for numero, pelicula in enumerate(peliculas, start=1):
        tabla.add_row(
            str(numero),
            _texto(pelicula["titulo"]),
            _texto(pelicula["anio"]),
        )
    consola.print(tabla)


def mostrar_ficha(pelicula):
    """Muestra la ficha completa de una película y sus calificaciones.

    Args:
        pelicula: Diccionario simplificado de omdb_api.obtener_pelicula.
    """
    panel = Panel(
        _armar_texto_ficha(pelicula),
        title=_texto(pelicula["titulo"]),
        expand=False,
    )
    consola.print(panel)
    consola.print(_armar_tabla_calificaciones(pelicula["calificaciones"]))


def mostrar_error(mensaje):
    """Muestra un mensaje de error en rojo.

    Args:
        mensaje: Texto del error.
    """
    consola.print(f"[bold red]Error:[/bold red] {escape(mensaje)}")


def mostrar_aviso(mensaje):
    """Muestra un mensaje informativo en amarillo.

    Args:
        mensaje: Texto del aviso.
    """
    consola.print(f"[yellow]{escape(mensaje)}[/yellow]")


def mostrar_menu(opciones):
    """Muestra las opciones del menú principal.

    Args:
        opciones: Lista de tuplas (clave, descripción), por ejemplo
            [("1", "Buscar película"), ("0", "Salir")].
    """

    consola.print("\n[bold]Buscador de películas[/bold]")
    for clave, descripcion in opciones:
        consola.print(f"  [cyan]{clave}[/cyan]. {escape(descripcion)}")


def mostrar_historial(entradas):
        """Muestra el historial de consultas, la más reciente primero.
        Args:
        entradas: Lista no vacía de entradas, como la devuelve
        historial.cargar_historial.
        """

        fuentes = list(entradas[0]["calificaciones"])

        tabla = Table(title="Historial de consultas")
        tabla.add_column("Fecha")
        tabla.add_column("Título", style="bold")
        tabla.add_column("Año", justify="center")
        for fuente in fuentes:
            tabla.add_column(fuente, justify="right")

        for entrada in reversed(entradas):
            valores = [_texto(entrada["calificaciones"][f]) for f in fuentes]
        tabla.add_row(
            _texto(entrada["fecha"]),
            _texto(entrada["titulo"]),
            _texto(entrada["anio"]),
            *valores,
        )
        consola.print(tabla)
