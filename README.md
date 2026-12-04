# Buscador de artistas

Este es un programa de consola en Python, que sirve para buscar artistas en la API pública de Deezer
y mostrar sus canciones mas populares, junto con sus álbumes.
Las búsquedas se guardan en un historial local.

## Requisitos

- Python 3.14 o superior
- Conexión a internet (la API de Deezer no requiere clave)

## Instalación 

"""bash
git clone <URL-del-repositorio>
cd buscador-artistas
python -m venv venv
venv\Scripts\activate        # En macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
"""

## Uso

## Librerías externas

- `requests`: consultas HTTP a la API de Deezer.
- `rich`: tablas y colores en la consola.   