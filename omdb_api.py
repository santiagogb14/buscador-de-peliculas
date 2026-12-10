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
        raise ErrorOmdb(f"OMDb informó un error: {mensaje}")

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
