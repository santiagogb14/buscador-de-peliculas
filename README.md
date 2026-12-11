# Buscador de películas

Programa de consola en Python que busca películas en la API de
[OMDb](https://www.omdbapi.com/) y muestra su ficha (año, director,
elenco, sinopsis, premios) junto con sus calificaciones según IMDb,
Rotten Tomatoes y Metacritic. Cada consulta se guarda en un historial
local que se puede revisar y exportar a CSV.

Trabajo final de Programación 1, Ciencia de Datos (ISTEA, 2026).

## Funcionalidades

- Búsqueda de películas por título, con filtro opcional por año.
- Ficha completa de la película elegida.
- Tabla de calificaciones: IMDb, Rotten Tomatoes y Metacritic.
- Historial de consultas guardado en `historial.json`.
- Exportación del historial a `historial.csv`.
- Manejo de errores: sin conexión, sin resultados, clave inválida,
  límite de consultas y archivos dañados.

## Estructura del proyecto

```
.
├── main.py            # menú y flujo principal
├── omdb_api.py        # consultas a la API de OMDb
├── historial.py       # lectura, escritura y exportación del historial
├── vista.py           # presentación por consola con rich
├── requirements.txt   # dependencias del programa
├── .env.example       # modelo del archivo de configuración
└── README.md
```

Cada módulo tiene una única responsabilidad:

- `omdb_api.py` obtiene y simplifica los datos de la API.
- `historial.py` guarda y lee los datos en disco.
- `vista.py` muestra la información en pantalla.
- `main.py` coordina a los anteriores y no hace nada más.

## Requisitos

- Python 3.10 o superior
- Conexión a internet
- Una clave gratuita de OMDb: https://www.omdbapi.com/apikey.aspx

## Instalación

```bash
git clone <https://github.com/santiagogb14/buscador-de-peliculas>
cd <carpeta-del-repositorio>
python -m venv .venv
.venv\Scripts\activate        # En macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Configuración de la clave

1. Copiá `.env.example` como `.env`.
2. Reemplazá el valor de `OMDB_API_KEY` por tu clave.

El archivo `.env` está en el `.gitignore`: la clave nunca se sube al
repositorio.

## Uso

```bash
python main.py
```

Menú principal:

```
1. Buscar película
2. Ver historial de consultas
3. Exportar historial a CSV
0. Salir
```

Al buscar una película se pide el título y, opcionalmente, el año.
Se muestra una tabla numerada de resultados, se elige uno y se muestra
su ficha con las calificaciones. Cada ficha consultada queda registrada
en el historial.

## Librerías externas

| Librería | Uso |
|---|---|
| `requests` | Consultas HTTP a la API de OMDb |
| `rich` | Tablas, paneles y colores en la consola |
| `python-dotenv` | Lectura de la clave desde el archivo `.env` |

## Calidad del código

El código sigue PEP 8 y documenta con docstrings según PEP 257. Para
verificarlo (herramientas opcionales, no forman parte de
`requirements.txt`):

```bash
python -m pip install flake8 pydocstyle
python -m flake8 main.py omdb_api.py historial.py vista.py
python -m pydocstyle --convention=pep257 --add-ignore=D401 *.py
```

## Créditos

Datos provistos por [OMDb API](https://www.omdbapi.com/), bajo licencia
CC BY-NC 4.0 (uso no comercial).

## Autor

Santiago Cagigas, ISTEA, Programación 1, 2026.