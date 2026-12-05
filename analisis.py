# ==================== IMPORTACIONES ====================

import csv
import io
import json
import math
import os
import re
import tempfile
from datetime import datetime
import pandas as pd


COLUMNAS_REQUERIDAS = ["track_name", "artist(s)_name", "released_month", "streams"]
COLUMNAS_HISTORIAL = ["tipo", "consulta", "cantidad_resultados", "fecha_hora"]

# ==================== CARGA DEL DATASET ====================

def _leer_texto(ruta):
    with open(ruta, mode="rb") as archivo:
        contenido = archivo.read()


    if b"\xef\xbf\xbd" in contenido:
        return contenido.decode("utf-8-sig", errors="replace")

    try:
        return contenido.decode("utf-8-sig")
    except UnicodeDecodeError:
        return contenido.decode("latin-1")


def cargar_datos(ruta="spotify-2023.csv"):
    # Todo se lee como texto para no convertir "7" en "7.0" ni "NA" en vacío.
    df = pd.read_csv(io.StringIO(_leer_texto(ruta)), dtype=str, keep_default_na=False)
    faltantes = [col for col in COLUMNAS_REQUERIDAS if col not in df.columns]
    if faltantes:
        raise ValueError("Faltan columnas en el dataset: " + ", ".join(faltantes))

    encabezados = list(df.columns)
    datos = df.fillna("").to_dict(orient="records")
    return encabezados, datos



# ==================== BÚSQUEDA ====================

def _normalizar(texto):
    return str(texto).casefold().replace(" ", "")


def buscar_registros(datos, campo, termino):
    termino = _normalizar(termino).strip()
    if not termino:
        return []

    return [c for c in datos if termino in _normalizar(c.get(campo, ""))]
    
def cargar_dataframe(ruta="spotify-2023.csv"):
    df = pd.read_csv(ruta, encoding="latin-1")
    df["streams_num"] = pd.to_numeric(
        df["streams"].astype(str).str.replace(",","").str.strip(),
        errors="coerce"
    )
    df["bpm_num"] = pd.to_numeric(df["bpm"], errors="coerce")
    df["released_year_num"] = pd.to_numeric(df["released_year"], errors="coerce")
    df["released_month_num"] = pd.to_numeric(df["released_month"], errors="coerce")
    return df

# ==================== ESTADÍSTICAS ====================

def _a_numero(valor):
    """Convierte un texto a número finito; devuelve None si no es posible."""
    try:
        numero = float(str(valor).replace(",", "").strip())
    except ValueError:
        return None
    return numero if math.isfinite(numero) else None


def calcular_estadisticas(datos, campo):
    valores = [str(c.get(campo, "")).strip() for c in datos]
    valores = [v for v in valores if v]
    numeros = [n for n in map(_a_numero, valores) if n is not None]

    # Una columna es numérica si casi todos sus valores lo son. Así se tolera
    # algún dato corrupto sin tratar como numéricos los títulos como "1999".
    if not numeros or len(numeros) < 0.9 * len(valores):
        return None

    return {
        "maximo": max(numeros),
        "minimo": min(numeros),
        "promedio": math.fsum(numeros) / len(numeros),
        "cantidad": len(numeros)
    }


# ==================== CANCIONES POR STREAMS ====================

def leer_entero(texto):
    """Acepta 1000000, 1,000,000, 1.000.000 o 1 000 000. Devuelve None si no es válido."""
    texto = str(texto).strip()
    if not re.fullmatch(r"[0-9]+|[0-9]{1,3}([,. ])[0-9]{3}(\1[0-9]{3})*", texto):
        return None
    return int(re.sub(r"[,. ]", "", texto))


def canciones_por_streams(datos, valor):
    resultados = []

    for cancion in datos:
        streams = _a_numero(cancion.get("streams", ""))

        if streams is not None and streams > valor:
            resultados.append(cancion)

    return resultados


# ==================== RESUMEN GENERAL ====================

def generar_resumen(encabezados, datos):
    df = pd.DataFrame(datos)
    resumen = {
        "total_registros": len(df),
        "valores_unicos": {},
        "maximos_minimos": {}
    }

    campos_texto = ["track_name", "artist(s)_name", "key", "mode"]

    for campo in campos_texto:
        if campo in encabezados:
           validos = df[campo].astype(str).str.strip()
           validos = validos[validos != ""]
           resumen["valores_unicos"][campo] = int(validos.nunique())

    campos_numericos = ["streams", "bpm", "released_year"]

    for campo in campos_numericos:
        if campo in encabezados:
            estadisticas = calcular_estadisticas(datos, campo)

            if estadisticas is not None:
                resumen["maximos_minimos"][campo] = {
                    "maximo": estadisticas["maximo"],
                    "minimo": estadisticas["minimo"]
                }

    return resumen
    
# ==================== LECTURA Y ESCRITURA SEGURA DE JSON ====================

def _escribir_json(contenido, ruta):
    # Se escribe en un temporal y luego se reemplaza: si el programa se cierra
    # a mitad de la escritura, el archivo anterior queda intacto.
    carpeta = os.path.dirname(os.path.abspath(ruta))
    descriptor, temporal = tempfile.mkstemp(dir=carpeta, suffix=".tmp")
    try:
        with os.fdopen(descriptor, mode="w", encoding="utf-8") as archivo:
            json.dump(contenido, archivo, indent=4, ensure_ascii=False)
        os.replace(temporal, ruta)
    finally:
        if os.path.exists(temporal):
            os.remove(temporal)


def _leer_json(ruta, tipo_esperado, por_defecto):
    if not os.path.exists(ruta):
        return por_defecto

    try:
        with open(ruta, mode="r", encoding="utf-8-sig") as archivo:
            contenido = json.load(archivo)
        if not isinstance(contenido, tipo_esperado):
            raise ValueError("estructura inesperada")
    except ValueError:
        # Archivo vacío o dañado: se conserva una copia y se empieza de nuevo.
        copia = f"{ruta}.corrupto-{datetime.now():%Y%m%d-%H%M%S-%f}"
        os.replace(ruta, copia)
        print(f"Aviso: {ruta} estaba dañado. Se guardó una copia en {copia}")
        return por_defecto

    return contenido

# ==================== GUARDAR Y RECUPERAR RESULTADOS JSON ====================

def cargar_resultados(ruta="resultados.json"):
    return _leer_json(ruta, list, [])


def guardar_resultado(tipo, consulta, resultado, ruta="resultados.json"):
    resultados = cargar_resultados(ruta)

    resultados.append({
        "tipo": tipo,
        "consulta": consulta,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "resultado": resultado
    })

    _escribir_json(resultados, ruta)


# ==================== GUARDAR Y RECUPERAR RESUMEN JSON ====================

def guardar_resumen(resumen, ruta="resumen.json"):
    _escribir_json(resumen, ruta)


def cargar_resumen(ruta="resumen.json"):
    return _leer_json(ruta, dict, None)


# ==================== HISTORIAL DE CONSULTAS CSV ====================

def registrar_consulta(tipo, consulta, cantidad, ruta="historial.csv"):
    archivo_nuevo = not os.path.exists(ruta) or os.path.getsize(ruta) == 0

    nueva_fila = pd.DataFrame([{
        "tipo": tipo,
        "consulta": consulta,
        "cantidad_resultados": cantidad,
        "fecha_hora": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }])

    nueva_fila.to_csv(ruta, mode="a", index=False, header=archivo_nuevo, encoding="utf-8")


def cargar_historial(ruta="historial.csv"):
    if not os.path.exists(ruta):
        return []

    with open(ruta, mode="r", encoding="utf-8-sig", errors="replace", newline="") as archivo:
        return [
            {col: fila.get(col) or "" for col in COLUMNAS_HISTORIAL}
            for fila in csv.DictReader(archivo)
        ]

# ==================== DATOS PARA GRÁFICOS ====================

def obtener_top_artistas(datos, top_n=10):
    conteo = {}
    for cancion in datos:
        # Las colaboraciones ("A, B") cuentan para cada artista por separado.
        nombres = {n.strip() for n in cancion.get("artist(s)_name", "").split(",")}
        for nombre in nombres - {""}:
            conteo[nombre] = conteo.get(nombre, 0) + 1

    mejores = sorted(conteo.items(), key=lambda par: (-par[1], par[0]))[:top_n]
    return [nombre for nombre, _ in mejores], [cantidad for _, cantidad in mejores]


def obtener_promstreams_mes(datos):
    por_mes = {}
    for cancion in datos:
        streams = _a_numero(cancion.get("streams", ""))
        mes = _a_numero(cancion.get("released_month", ""))
        if streams is not None and mes in range(1, 13):
            por_mes.setdefault(int(mes), []).append(streams)

    meses = sorted(por_mes)
    promedio_mill = [round(math.fsum(por_mes[m]) / len(por_mes[m]) / 1_000_000, 2) for m in meses]
    return meses, promedio_mill

# ==================== EXPORTAR RESULTADOS CSV ====================

def exportar_resultados_csv(resultados, ruta_salida):
    if not resultados:
        return False

    try:
        pd.DataFrame(resultados).to_csv(ruta_salida, index=False, encoding="utf-8-sig")
    except OSError:
        # Por ejemplo: archivo abierto en Excel o carpeta sin permisos.
        return False
    return True
