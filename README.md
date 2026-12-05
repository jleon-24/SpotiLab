# SpotiLab 🎵
### Explorador y analizador de datos de Spotify

## 1. Descripción del proyecto

SpotiLab es una aplicación desarrollada en Python que permite explorar, consultar y analizar información musical a partir del conjunto de datos `spotify-2023.csv`.

El proyecto cuenta con una interfaz gráfica desarrollada con PyQt5 y herramientas de análisis y visualización de datos mediante Pandas y Matplotlib.

## 2. Funcionalidades

- **Búsqueda de registros:** permite consultar canciones y artistas según los criterios ingresados.
- **Filtros por reproducciones:** permite filtrar canciones según su número de streams.
- **Estadísticas:** calcula información descriptiva sobre los datos.
- **Resumen general:** presenta una síntesis de los registros analizados.
- **Gráficos:** muestra visualizaciones sobre los artistas y las reproducciones.
- **Historial:** permite consultar información de operaciones anteriores.
- **Exportación:** permite guardar resultados en archivos CSV.

## 3. Tecnologías utilizadas

- Python: lenguaje de programación.
- pip: gestor de paquetes para instalar dependencias.
- PyQt5: desarrollo de la interfaz gráfica.
- Pandas: lectura y análisis de datos.
- Matplotlib: generación de gráficos.
- CSV: lectura y exportación de datos.
- JSON: almacenamiento de resultados y resúmenes.

## 4. Archivos principales

| Archivo | Descripción |
|---|---|
| `interfaz.py` | Contiene la interfaz gráfica y conecta sus controles con las funciones del programa. |
| `analisis.py` | Contiene las funciones de búsqueda, filtrado, estadísticas y almacenamiento. |
| `graficos.py` | Contiene las funciones encargadas de generar las visualizaciones. |
| `principal.py` | Contiene la versión de consola del proyecto. |
| `spotify-2023.csv` | Archivo principal con los datos musicales. |
| `spotify-2023-50.csv` | Archivo con un subconjunto de 50 registros. |
| `requirements.txt` | Lista las dependencias necesarias para ejecutar el proyecto. |

## 5. Requisitos previos

- Tener Python 3 instalado.
- Contar con pip.
- Descargar o clonar este repositorio.
- Verificar que los archivos del proyecto estén disponibles.

## 6. Instalación

Abrir una terminal dentro de la carpeta del proyecto y ejecutar:

```bash
python -m pip install -r requirements.txt
```

Este comando instala las dependencias necesarias para el funcionamiento de la aplicación.

## 7. Ejecución

Para iniciar la aplicación gráfica, ejecutar:

```bash
python interfaz.py
```

**Importante:** `interfaz.py` es el punto de entrada de la aplicación gráfica. `principal.py` corresponde a la versión de consola y no abre la ventana de PyQt5.

## 8. Integrantes

- Johan Romero
- Andrés Castiblanco
- Nicolás Delgado
- Felipe León
- Miguel Joya


