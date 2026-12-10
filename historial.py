"""Persistencia del historial de películas consultadas.

El historial se guarda en un archivo JSON junto al programa y puede
exportarse a un archivo CSV. Este módulo no muestra nada en pantalla.
"""

import csv
import json
from datetime import datetime
from pathlib import Path

CARPETA_DATOS = Path(__file__).parent
ARCHIVO_HISTORIAL = CARPETA_DATOS / "historial.json"
ARCHIVO_CSV = CARPETA_DATOS / "historial.csv"
FORMATO_FECHA = "%Y-%m-%d %H:%M"
COLUMNAS_BASE = ["fecha", "titulo", "anio"]
MENSAJE_ARCHIVO_DANADO = (
    "No se pudo leer el historial. Revisá o borrá el archivo "
    f"{ARCHIVO_HISTORIAL.name} para empezar de nuevo."
)


class ErrorHistorial(Exception):
    """Error al leer, guardar o exportar el historial."""


def cargar_historial():
    """Lee el historial guardado en disco.

    Returns:
        Lista de entradas (diccionarios), de la más antigua a la más
        reciente. La lista está vacía si todavía no existe el archivo.

    Raises:
        ErrorHistorial: Si el archivo no se puede leer o está dañado.
    """
    try:
        with open(ARCHIVO_HISTORIAL, encoding="utf-8") as archivo:
            entradas = json.load(archivo)
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as error:
        raise ErrorHistorial(MENSAJE_ARCHIVO_DANADO) from error

    if not isinstance(entradas, list):
        raise ErrorHistorial(MENSAJE_ARCHIVO_DANADO)
    return entradas


def _guardar_historial(entradas):
    """Escribe en disco la lista completa de entradas.

    Args:
        entradas: Lista de diccionarios a guardar.

    Raises:
        ErrorHistorial: Si no se puede escribir el archivo.
    """
    try:
        with open(ARCHIVO_HISTORIAL, "w", encoding="utf-8") as archivo:
            json.dump(entradas, archivo, ensure_ascii=False, indent=2)
    except OSError as error:
        raise ErrorHistorial("No se pudo guardar el historial.") from error


def _crear_entrada(pelicula):
    """Arma la entrada del historial para una película consultada.

    Args:
        pelicula: Diccionario simplificado de omdb_api.obtener_pelicula.

    Returns:
        Diccionario con la fecha de la consulta y los datos esenciales
        de la película.
    """
    return {
        "fecha": datetime.now().strftime(FORMATO_FECHA),
        "imdb_id": pelicula["imdb_id"],
        "titulo": pelicula["titulo"],
        "anio": pelicula["anio"],
        "calificaciones": pelicula["calificaciones"],
    }


def registrar_consulta(pelicula):
    """Agrega una película consultada al final del historial.

    Args:
        pelicula: Diccionario simplificado de omdb_api.obtener_pelicula.

    Raises:
        ErrorHistorial: Si el historial no se puede leer o guardar.
    """
    entradas = cargar_historial()
    entradas.append(_crear_entrada(pelicula))
    _guardar_historial(entradas)


def _entrada_a_fila(entrada):
    """Convierte una entrada del historial en una fila plana para CSV.

    Args:
        entrada: Diccionario creado por _crear_entrada.

    Returns:
        Diccionario con una clave por columna del CSV.
    """
    fila = {clave: entrada[clave] for clave in COLUMNAS_BASE}
    fila.update(entrada["calificaciones"])
    return fila


def exportar_csv(entradas):
    """Exporta las entradas del historial a un archivo CSV.

    El archivo se guarda con codificación UTF-8 con BOM para que Excel
    muestre bien los acentos.

    Args:
        entradas: Lista de entradas, como la devuelve cargar_historial.

    Returns:
        Ruta (Path) del archivo CSV generado.

    Raises:
        ErrorHistorial: Si no hay entradas o no se puede escribir.
    """
    if not entradas:
        raise ErrorHistorial("No hay consultas para exportar.")

    columnas = COLUMNAS_BASE + list(entradas[0]["calificaciones"])
    filas = [_entrada_a_fila(entrada) for entrada in entradas]
    try:
        with open(
            ARCHIVO_CSV, "w", newline="", encoding="utf-8-sig"
        ) as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=columnas)
            escritor.writeheader()
            escritor.writerows(filas)
    except OSError as error:
        raise ErrorHistorial("No se pudo exportar el historial.") from error

    return ARCHIVO_CSV
