"""Acceso a la API de OMDb (Open Movie Database).

Este módulo reúne las funciones que consultan la API y devuelven los
datos ya simplificados, para que el resto del programa no dependa del
formato original de las respuestas.
"""

import os

import requests

from dotenv import load_dotenv

URL_BASE = "https://www.omdbapi.com/"
TIMEOUT_SEGUNDOS = 10

VALOR_AUSENTE = "N/A"

CAMPOS_FICHA = {
    "anio": "Year",
    "clasificacion": "Rated",
    "duracion": "Runtime",
    "generos": "Genre",
    "director": "Director",
    "actores": "Actors",
    "sinopsis": "Plot",
    "premios": "Awards",
}

NOMBRES_FUENTES = {
    "Internet Movie Database": "IMDb",
    "Rotten Tomatoes": "Rotten Tomatoes",
    "Metacritic": "Metacritic",
}

MENSAJES_ERROR = {
    "Invalid API key!": "La clave de OMDb no es válida.",
    "Too many results.": "Demasiados resultados. Sé más específico.",
    "Request limit reached!": "Se alcanzó el límite diario de OMDb.",
    "Incorrect IMDb ID.": "Identificador de película inválido.",
}

load_dotenv()


class ErrorOmdb(Exception):
    """Error al consultar la API de OMDb."""


class NoEncontrado(ErrorOmdb):
    """OMDb no encontró resultados para la consulta."""


def _obtener_clave():
    """Devuelve la clave de OMDb guardada en la variable de entorno.

    Returns:
        La clave de la API como texto.

    Raises:
        ErrorOmdb: Si la variable OMDB_API_KEY no está definida.
    """
    clave = os.getenv("OMDB_API_KEY")
    if not clave:
        raise ErrorOmdb(
            "Falta la clave de OMDb. Definí OMDB_API_KEY en el archivo .env."
        )
    return clave


def _consultar(parametros):
    """Hace un GET a OMDb y devuelve la respuesta como diccionario.

    Agrega la clave de la API a los parámetros recibidos.

    Args:
        parametros: Diccionario con los parámetros de la consulta,
            por ejemplo {"s": "Matrix"}.

    Returns:
        Diccionario con el JSON de la respuesta.

    Raises:
        NoEncontrado: Si OMDb no encuentra resultados.
        ErrorOmdb: Si falla la conexión, la respuesta no es válida o
            OMDb informa otro error.
    """
    parametros = {**parametros, "apikey": _obtener_clave()}
    try:
        respuesta = requests.get(
            URL_BASE, params=parametros, timeout=TIMEOUT_SEGUNDOS
        )
        datos = respuesta.json()
    except requests.exceptions.Timeout as error:
        raise ErrorOmdb("La consulta tardó demasiado en responder.") from error
    except requests.exceptions.ConnectionError as error:
        raise ErrorOmdb(
            "No se pudo conectar. Revisá tu conexión a internet."
        ) from error
    except ValueError as error:
        raise ErrorOmdb(
            "La respuesta de OMDb no tiene un formato válido."
        ) from error

    if datos.get("Response") == "False":
        mensaje = datos.get("Error", "error desconocido")
        if mensaje == "Movie not found!":
            raise NoEncontrado("No se encontraron resultados.")
        raise ErrorOmdb(
            MENSAJES_ERROR.get(mensaje, f"OMDb informó un error: {mensaje}")
        )

    return datos


def _simplificar_resultado(resultado):
    """Reduce un resultado de búsqueda a los campos que usa el programa.

    Args:
        resultado: Diccionario de un resultado tal como lo devuelve OMDb.

    Returns:
        Diccionario con las claves "imdb_id", "titulo" y "anio".
    """
    return {
        "imdb_id": resultado["imdbID"],
        "titulo": resultado["Title"],
        "anio": resultado["Year"],
    }


def buscar_peliculas(titulo, anio=None):
    """Busca películas en OMDb por título.

    Args:
        titulo: Texto a buscar, por ejemplo "Matrix".
        anio: Año de estreno para filtrar los resultados (opcional).

    Returns:
        Lista de diccionarios simplificados (ver _simplificar_resultado)
        con hasta diez resultados. La lista está vacía si no hay
        coincidencias.

    Raises:
        ErrorOmdb: Si la consulta a la API falla.
    """
    parametros = {"s": titulo, "type": "movie"}
    if anio:
        parametros["y"] = anio

    try:
        datos = _consultar(parametros)
    except NoEncontrado:
        return []

    return [_simplificar_resultado(pelicula) for pelicula in datos["Search"]]


def _limpiar(valor):
    """Convierte el marcador de dato ausente de OMDb en None.

    Args:
        valor: Texto tal como lo devuelve OMDb, o None.

    Returns:
        El mismo valor, o None si OMDb lo marca como "N/A".
    """
    return None if valor == VALOR_AUSENTE else valor


def _extraer_calificaciones(calificaciones):
    """Ordena las calificaciones de la película por fuente.

    Args:
        calificaciones: Lista de diccionarios con las claves "Source"
            y "Value", como la devuelve OMDb.

    Returns:
        Diccionario con una clave por cada fuente de NOMBRES_FUENTES.
        El valor es el texto de la calificación (por ejemplo "83%")
        o None si OMDb no la informa.
    """
    encontradas = {item["Source"]: item["Value"] for item in calificaciones}
    return {
        nombre: encontradas.get(fuente_omdb)
        for fuente_omdb, nombre in NOMBRES_FUENTES.items()
    }


def _simplificar_pelicula(datos):
    """Reduce los datos de una película a los campos que usa el programa.

    Args:
        datos: Diccionario de una película tal como lo devuelve OMDb.

    Returns:
        Diccionario con "imdb_id", "titulo", los campos de CAMPOS_FICHA
        (None si faltan) y "calificaciones".
    """
    ficha = {"imdb_id": datos["imdbID"], "titulo": datos["Title"]}
    for clave, campo_omdb in CAMPOS_FICHA.items():
        ficha[clave] = _limpiar(datos.get(campo_omdb))
    ficha["calificaciones"] = _extraer_calificaciones(
        datos.get("Ratings", [])
    )
    return ficha


def obtener_pelicula(imdb_id):
    """Obtiene la ficha completa de una película por su ID de IMDb.

    Args:
        imdb_id: Identificador de IMDb, por ejemplo "tt0133093".

    Returns:
        Diccionario simplificado (ver _simplificar_pelicula).

    Raises:
        ErrorOmdb: Si la consulta falla o el identificador no existe.
    """
    datos = _consultar({"i": imdb_id, "plot": "short"})
    return _simplificar_pelicula(datos)
