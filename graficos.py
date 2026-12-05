# ==================== IMPORTACIONES ====================
from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import analisis

# ==================== GRÁFICO 1: TOP ARTISTAS ====================

def canvas_artistas(datos, top_n=10):
    artistas, cantidades = analisis.obtener_top_artistas(datos, top_n)
    
    figura = Figure(figsize=(6,4), dpi=100)
    ejes = figura.add_subplot(111)
    
    if not artistas:
        ejes.set_title("No hay datos de artistas para graficar", fontsize=10)
        return FigureCanvas(figura)

    artistas_inv = artistas[::-1]
    cantidades_inv = cantidades[::-1]
    
    barras = ejes.barh(artistas_inv, cantidades_inv, color="#1DB954", edgecolor="#191414")
    ejes.set_title(f"Top {len(artistas)} Artistas con Más Canciones en Spotify (2023)", fontsize=10, fontweight="bold")
    ejes.set_xlabel("Cantidad de canciones")
    ejes.set_ylabel("Artista")
    ejes.grid(axis="x", linestyle="--", alpha=0.5)
    
    for barra in barras:
        ancho = barra.get_width()
        ejes.text(
            ancho + 0.4,
            barra.get_y() + barra.get_height() / 2,
            f"{int(ancho)}",
            va="center",
            fontsize=8
        )
        
    ejes.set_xlim(0, max(cantidades_inv) + 4)
    figura.tight_layout()
    
    return FigureCanvas(figura)

# ==================== GRÁFICO 2: STREAMS POR MES ====================

def canvas_streams_mes(datos):
    meses, promedios = analisis.obtener_promstreams_mes(datos)
    nombres_meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    etiquetas = [nombres_meses[m - 1] for m in meses]

    figura = Figure(figsize=(6, 4), dpi=100)
    ejes = figura.add_subplot(111)

    if not meses:
        ejes.set_title("No hay datos de streams por mes para graficar", fontsize=10)
        return FigureCanvas(figura)

    ejes.plot(
        etiquetas,
        promedios,
        marker="o",
        color="#191414",
        linewidth=2,
        markersize=6,
        markerfacecolor="#1DB954"
    )
    ejes.set_title("Promedio de Streams según Mes de Lanzamiento", fontsize=10, fontweight="bold")
    ejes.set_xlabel("Mes de lanzamiento")
    ejes.set_ylabel("Promedio de streams (millones)")
    ejes.grid(True, linestyle="--", alpha=0.5)

    for i, val in enumerate(promedios):
        ejes.annotate(
            f"{val:.0f}M",
            (etiquetas[i], promedios[i]),
            textcoords="offset points",
            xytext=(0, 7),
            ha="center",
            fontsize=8
        )

    ejes.set_ylim(0, max(max(promedios) * 1.15, 1))
    figura.tight_layout()

    return FigureCanvas(figura)
