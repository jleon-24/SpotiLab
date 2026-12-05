# ==================== IMPORTACIONES ====================

import csv
import json
import os
from datetime import datetime
import pandas as pd


# ==================== CARGA DEL DATASET ====================

def cargar_datos(ruta="spotify-2023.csv"):

    df = pd.read_csv(ruta, encoding="latin-1")
    encabezados = list(df.columns)
    datos = df.fillna("").astype(str).to_dict(orient="records")
    return encabezados, datos

# ==================== BÚSQUEDA ====================

def buscar_registros(datos, campo, termino):
    coincidencias = []
    termino = termino.lower().replace(" ", "")

    for cancion in datos:
        valor = cancion[campo].lower().replace(" ", "")

        if termino in valor:
            coincidencias.append(cancion)

    return coincidencias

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

# ====================== BÚSQUEDA ======================

def buscar_registros(datos, campo, termino):
    coincidencias = []
    terminno = termino.lower().replace(" ","")
    
    for cancion in datos:
        valor = str(cancion.get(campo, "")).lower().replace(" ","")
        if termino in valor:
            coincidencias.append(cancion)
    
    return coincidencias


# ==================== ESTADÍSTICAS ====================

def calcular_estadisticas(datos, campo):
    df = pd.DataFrame(datos)
    if campo not in df.columns:
        return None
    
    serie = pd.to_numeric(
        df[campo].astype(str).str.replace(",","").str.strip(),
        errors="coerce"
    ).dropna()
    
    if len(serie) == 0:
        return None

    return {
        "maximo": float(serie.max()),
        "minimo": float(serie.min()),
        "promedio": float(serie.mean()),
        "cantidad": int(serie.count())
    }


# ==================== CANCIONES POR STREAMS ====================

def canciones_por_streams(datos, valor):
    resultados = []

    for cancion in datos:
        try:
            streams = int(str(cancion["streams"]).replace(",", "").strip())

            if streams > valor:
                resultados.append(cancion)

        except (ValueError, AttributeError, KeyError):
            continue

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


# ==================== GUARDAR Y RECUPERAR RESULTADOS JSON ====================

def cargar_resultados(ruta="resultados.json"):
    if not os.path.exists(ruta):
        return []

    with open(ruta, mode="r", encoding="utf-8") as archivo:
        resultados = json.load(archivo)

    return resultados


def guardar_resultado(tipo, consulta, resultado, ruta="resultados.json"):
    resultados = cargar_resultados(ruta)

    nuevo_resultado = {
        "tipo": tipo,
        "consulta": consulta,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "resultado": resultado
    }

    resultados.append(nuevo_resultado)

    with open(ruta, mode="w", encoding="utf-8") as archivo:
        json.dump(resultados, archivo, indent=4, ensure_ascii=False)


# ==================== GUARDAR Y RECUPERAR RESUMEN JSON ====================
 
def guardar_resumen(resumen, ruta="resumen.json"):
    with open(ruta, mode="w", encoding="utf-8") as archivo:
        json.dump(resumen, archivo, indent=4, ensure_ascii=False)


def cargar_resumen(ruta="resumen.json"):
    if not os.path.exists(ruta):
        return None

    with open(ruta, mode="r", encoding="utf-8") as archivo:
        resumen = json.load(archivo)

    return resumen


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

    df = pd.read_csv(ruta, encoding="utf-8")
    return df.fillna("").astype(str).to_dict(orient="records")

# ==================== DATOS PARA GRÁFICOS ====================

def obtener_top_artistas(datos, top_n=10):
    df = pd.DataFrame(datos)
    conteo = df["artist(s)_name"].value_counts().head(top_n)
    artistas = list(conteo.index)
    cantidades = [int(x) for x in conteo.values]
    return artistas, cantidades

def obtener_promstreams_mes(datos):
    df = pd.DataFrame(datos)
    df["streams_num"] = pd.to_numeric(
        df["streams"].astype(str).str.replace(",","").str.strip(),
        errors="coerce"
    )
    df["mes_num"] = pd.to_numeric(df["released_month"], errors="coerce")
    
    agrupado = (
        df.dropna(subset=["streams_num", "mes_num"])
        .groupby("mes_num")["streams_num"]
        .mean()
        .sort_index()
    )
    
    meses = [int(m) for m in agrupado.index]
    promedio_mill = [round(float(v) / 1_000_000, 2) for v in agrupado.values]
    return meses, promedio_mill

# ==================== EXPORTAR RESULTADOS CSV ====================

def exportar_resultados_csv(resultados, ruta_salida):
    if not resultados:
        return False

    df = pd.DataFrame(resultados)
    df.to_csv(ruta_salida, index=False, encoding="utf-8-sig")
    return True