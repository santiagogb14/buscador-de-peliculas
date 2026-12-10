# Buscador de películas
Este es un programa de consola en Python que busca películas en la API de OMDb
y muestra su ficha (año, director, elenco, sinopsis, premios) junto con
sus calificaciones según IMDb, Rotten Tomatoes y Metacritic.
Las consultas se guardan en un historial local.

## Requisitos

- Python 3.14 o superior
- Conexión a internet
- Una clave gratuita de OMDb: https://www.omdbapi.com/apikey.aspx

## Instalación

```bash
git clone <URL-del-repositorio>
cd <carpeta-del-repositorio>
python -m venv venv
venv\Scripts\activate        # En macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

## Configuración de la clave

1. Copiá `.env.example` como `.env`.
2. Reemplazá el valor de `OMDB_API_KEY` por tu clave.

El archivo `.env` no se sube al repositorio.

## Uso

## Librerías externas

- `requests`: consultas HTTP a la API de OMDb.
- `rich`: tablas y colores en la consola.
- `python-dotenv`: lectura de la clave desde el archivo `.env`.

## Créditos

Datos provistos por [OMDb API](https://www.omdbapi.com/)
(licencia CC BY-NC 4.0, uso no comercial).