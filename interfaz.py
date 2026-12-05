# ==================== IMPORTACIONES ====================

import os
import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QTableWidget,
    QTableWidgetItem, QTabWidget, QMessageBox, QFileDialog,
    QGroupBox, QTextEdit
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

import analisis
import graficos


# ==================== VENTANA PRINCIPAL ====================

class VentanaSpotiLab(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SpotiLab - Análisis de Datos Musicales (DataLab Hub)")
        self.resize(1200, 760)

        try:
            self.encabezados, self.datos = analisis.cargar_datos()
        except Exception as e:
            QMessageBox.critical(self, "Error de carga", f"No se pudo cargar spotify-2023.csv:\n{e}")
            sys.exit(1)

        self.resultados_actuales = list(self.datos)
        self.configurar_interfaz()

# ==================== CONFIGURACIÓN GENERAL ====================

    def configurar_interfaz(self):
        widget_central = QWidget()
        self.setCentralWidget(widget_central)
        layout_principal = QVBoxLayout(widget_central)

        encabezado_box = QWidget()
        encabezado_box.setStyleSheet("background-color: #191414; border-radius: 6px; padding: 10px;")
        layout_encabezado = QVBoxLayout(encabezado_box)

        titulo = QLabel("SpotiLab — Plataforma de Análisis de Canciones de Spotify (2023)")
        titulo.setFont(QFont("Segoe UI", 14, QFont.Bold))
        titulo.setStyleSheet("color: #1DB954;")

        integrantes = QLabel(
            "Grupo: Johan Romero • Andrés Castiblanco • Nicolás Delgado • Felipe León • Miguel Joya"
        )
        integrantes.setFont(QFont("Segoe UI", 9))
        integrantes.setStyleSheet("color: #FFFFFF;")

        layout_encabezado.addWidget(titulo)
        layout_encabezado.addWidget(integrantes)
        layout_principal.addWidget(encabezado_box)

        self.pestanas = QTabWidget()
        self.pestanas.addTab(self.crear_pestana_consultas(), "Consultas y Filtros")
        self.pestanas.addTab(self.crear_pestana_estadisticas(), "Estadísticas y Resumen")
        self.pestanas.addTab(self.crear_pestana_graficos(), "Gráficos")
        self.pestanas.addTab(self.crear_pestana_historial(), "Historial y Guardados")
        layout_principal.addWidget(self.pestanas)

        barra_inferior = QHBoxLayout()
        self.etiqueta_estado = QLabel(f"Dataset cargado: {len(self.datos)} canciones | {len(self.encabezados)} columnas")
        barra_inferior.addWidget(self.etiqueta_estado)
        barra_inferior.addStretch()

        boton_salir = QPushButton("Salir")
        boton_salir.setStyleSheet("background-color: #D9534F; color: white; font-weight: bold; padding: 6px 18px;")
        boton_salir.clicked.connect(self.close)
        barra_inferior.addWidget(boton_salir)

        layout_principal.addLayout(barra_inferior)

# ==================== CONSULTAS Y FILTROS ====================

    def crear_pestana_consultas(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        grupo_busqueda = QGroupBox("Búsqueda por columna")
        layout_busqueda = QHBoxLayout(grupo_busqueda)

        layout_busqueda.addWidget(QLabel("Columna:"))
        self.combo_campo_busqueda = QComboBox()
        self.combo_campo_busqueda.addItems(self.encabezados)
        if "artist(s)_name" in self.encabezados:
            self.combo_campo_busqueda.setCurrentText("artist(s)_name")
        layout_busqueda.addWidget(self.combo_campo_busqueda)

        layout_busqueda.addWidget(QLabel("Término:"))
        self.input_termino = QLineEdit()
        self.input_termino.setPlaceholderText("Ej: Taylor Swift, Feid, Major...")
        layout_busqueda.addWidget(self.input_termino)

        btn_buscar = QPushButton("Buscar")
        btn_buscar.setStyleSheet("background-color: #1DB954; color: white; font-weight: bold; padding: 5px 14px;")
        btn_buscar.clicked.connect(self.ejecutar_busqueda)
        layout_busqueda.addWidget(btn_buscar)

        layout.addWidget(grupo_busqueda)

        grupo_streams = QGroupBox("Filtro por Streams y Exportación")
        layout_streams = QHBoxLayout(grupo_streams)

        layout_streams.addWidget(QLabel("Streams mayores a:"))
        self.input_streams = QLineEdit()
        self.input_streams.setPlaceholderText("Ej: 1000000000")
        layout_streams.addWidget(self.input_streams)

        btn_filtrar_streams = QPushButton("Filtrar por Streams")
        btn_filtrar_streams.clicked.connect(self.ejecutar_filtro_streams)
        layout_streams.addWidget(btn_filtrar_streams)

        btn_mostrar_todo = QPushButton("Mostrar Todas")
        btn_mostrar_todo.clicked.connect(self.mostrar_todos_los_datos)
        layout_streams.addWidget(btn_mostrar_todo)

        btn_exportar = QPushButton("Exportar Resultados a CSV")
        btn_exportar.setStyleSheet("background-color: #0275D8; color: white; font-weight: bold; padding: 5px 14px;")
        btn_exportar.clicked.connect(self.exportar_csv)
        layout_streams.addWidget(btn_exportar)

        layout.addWidget(grupo_streams)

        self.etiqueta_conteo = QLabel(f"Mostrando {len(self.resultados_actuales)} registros")
        self.etiqueta_conteo.setFont(QFont("Segoe UI", 9, QFont.Bold))
        layout.addWidget(self.etiqueta_conteo)

        self.tabla_resultados = QTableWidget()
        self.tabla_resultados.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabla_resultados.horizontalHeader().setDefaultSectionSize(130)
        layout.addWidget(self.tabla_resultados)

        self.llenar_tabla_resultados(self.resultados_actuales)
        return tab

    def llenar_tabla_resultados(self, registros):
        self.resultados_actuales = registros
        self.etiqueta_conteo.setText(f"Mostrando {len(registros)} registros")

        self.tabla_resultados.clear()
        self.tabla_resultados.setRowCount(len(registros))
        self.tabla_resultados.setColumnCount(len(self.encabezados))
        self.tabla_resultados.setHorizontalHeaderLabels(self.encabezados)

        for fila_idx, cancion in enumerate(registros):
            for col_idx, col_nombre in enumerate(self.encabezados):
                valor = str(cancion.get(col_nombre, ""))
                self.tabla_resultados.setItem(fila_idx, col_idx, QTableWidgetItem(valor))

    def ejecutar_busqueda(self):
        campo = self.combo_campo_busqueda.currentText()
        termino = self.input_termino.text().strip()

        if not termino:
            QMessageBox.warning(self, "Campo vacío", "Por favor ingresa un término para buscar.")
            return

        coincidencias = analisis.buscar_registros(self.datos, campo, termino)
        self.llenar_tabla_resultados(coincidencias)

        consulta_texto = f"{campo}: {termino}"
        self.guardar_consulta("busqueda", consulta_texto, len(coincidencias), coincidencias)

        if len(coincidencias) == 0:
            QMessageBox.information(self, "Sin resultados", f"No se encontraron coincidencias para '{termino}' en '{campo}'.")

    def ejecutar_filtro_streams(self):
        valor = analisis.leer_entero(self.input_streams.text())
        if valor is None:
            QMessageBox.warning(self, "Valor inválido", "Ingresa un número entero válido de streams (sin letras ni signos).")
            return

        filtrados = analisis.canciones_por_streams(self.datos, valor)
        self.llenar_tabla_resultados(filtrados)

        consulta_texto = f"streams > {valor}"
        self.guardar_consulta("streams", consulta_texto, len(filtrados), filtrados)

    def mostrar_todos_los_datos(self):
        self.input_termino.clear()
        self.input_streams.clear()
        self.llenar_tabla_resultados(self.datos)

    def exportar_csv(self):
        if not self.resultados_actuales:
            QMessageBox.warning(self, "Sin datos", "No hay resultados en la tabla para exportar.")
            return

        ruta_salida, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar resultados como CSV",
            "resultados_spotilab.csv",
            "Archivos CSV (*.csv)"
        )

        if ruta_salida:
            exito = analisis.exportar_resultados_csv(self.resultados_actuales, ruta_salida)
            if exito:
                QMessageBox.information(self, "Exportación exitosa", f"Se exportaron {len(self.resultados_actuales)} registros en:\n{ruta_salida}")
            else:
                QMessageBox.warning(self, "Error", "No se pudo exportar el archivo CSV.")

    # ==================== ESTADÍSTICAS Y RESUMEN ====================

    def crear_pestana_estadisticas(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        grupo_stats = QGroupBox("Estadísticas Descriptivas por Columna Numérica")
        layout_stats = QVBoxLayout(grupo_stats)

        fila_control = QHBoxLayout()
        fila_control.addWidget(QLabel("Selecciona una columna:"))
        self.combo_stats = QComboBox()
        self.combo_stats.addItems(self.encabezados)
        if "streams" in self.encabezados:
            self.combo_stats.setCurrentText("streams")
        fila_control.addWidget(self.combo_stats)

        btn_calcular_stats = QPushButton("Calcular Estadísticas")
        btn_calcular_stats.setStyleSheet("background-color: #1DB954; color: white; font-weight: bold; padding: 5px 14px;")
        btn_calcular_stats.clicked.connect(self.ejecutar_estadisticas)
        fila_control.addWidget(btn_calcular_stats)
        fila_control.addStretch()

        layout_stats.addLayout(fila_control)

        self.texto_estadisticas = QTextEdit()
        self.texto_estadisticas.setReadOnly(True)
        self.texto_estadisticas.setMaximumHeight(140)
        self.texto_estadisticas.setFont(QFont("Consolas", 10))
        self.texto_estadisticas.setPlaceholderText("Selecciona una columna numérica (ej. streams, bpm, danceability_%) y presiona Calcular.")
        layout_stats.addWidget(self.texto_estadisticas)

        layout.addWidget(grupo_stats)

        grupo_resumen = QGroupBox("Resumen General del Dataset")
        layout_resumen = QVBoxLayout(grupo_resumen)

        btn_resumen = QPushButton("Generar y Guardar Resumen General")
        btn_resumen.clicked.connect(self.ejecutar_resumen_general)
        layout_resumen.addWidget(btn_resumen)

        self.texto_resumen = QTextEdit()
        self.texto_resumen.setReadOnly(True)
        self.texto_resumen.setFont(QFont("Consolas", 10))
        layout_resumen.addWidget(self.texto_resumen)

        layout.addWidget(grupo_resumen)

        self.ejecutar_resumen_general(guardar_en_historial=False)
        return tab

    def ejecutar_estadisticas(self):
        campo = self.combo_stats.currentText()
        stats = analisis.calcular_estadisticas(self.datos, campo)

        if stats is None:
            QMessageBox.warning(
                self,
                "Columna no numérica",
                f"La columna '{campo}' contiene texto y no permite cálculos estadísticos."
            )
            return

        salida = (
            f"Columna analizada: {campo}\n"
            f"----------------------------------------\n"
            f"Máximo:             {stats['maximo']:,.2f}\n"
            f"Mínimo:             {stats['minimo']:,.2f}\n"
            f"Promedio:           {stats['promedio']:,.2f}\n"
            f"Valores válidos:    {stats['cantidad']}"
        )
        self.texto_estadisticas.setText(salida)

        self.guardar_consulta("estadisticas", campo, stats["cantidad"], stats)

    def ejecutar_resumen_general(self, guardar_en_historial=True):
        resumen = analisis.generar_resumen(self.encabezados, self.datos)
        try:
            analisis.guardar_resumen(resumen)
        except OSError as e:
            QMessageBox.warning(self, "Error al guardar", f"No se pudo guardar el resumen:\n{e}")

        lineas = [
            f"Total de canciones registradas: {resumen['total_registros']}",
            "\n--- VALORES ÚNICOS (CAMPOS DE TEXTO) ---"
        ]
        for campo, cantidad in resumen["valores_unicos"].items():
            lineas.append(f"  • {campo}: {cantidad}")

        lineas.append("\n--- MÁXIMOS Y MÍNIMOS (CAMPOS NUMÉRICOS) ---")
        for campo, valores in resumen["maximos_minimos"].items():
            formato = ".0f" if campo == "released_year" else ",.0f"
            lineas.append(f"  • {campo}: Máx = {valores['maximo']:{formato}} | Mín = {valores['minimo']:{formato}}")

        self.texto_resumen.setText("\n".join(lineas))

        if guardar_en_historial:
            self.guardar_consulta("resumen", "general", resumen["total_registros"], resumen)

    # ==================== GUARDADO ====================

    def guardar_consulta(self, tipo, consulta, cantidad, resultado):
        # Un error de disco se informa al usuario en lugar de cerrar la aplicación.
        try:
            analisis.registrar_consulta(tipo, consulta, cantidad)
            analisis.guardar_resultado(tipo, consulta, resultado)
            self.actualizar_tablas_historial()
        except OSError as e:
            QMessageBox.warning(self, "Error al guardar", f"No se pudo guardar la consulta:\n{e}")

    # ==================== GRÁFICOS ====================

    def crear_pestana_graficos(self):
        tab = QWidget()
        layout = QHBoxLayout(tab)

        canvas_1 = graficos.canvas_artistas(self.datos, top_n=10)
        canvas_2 = graficos.canvas_streams_mes(self.datos)

        layout.addWidget(canvas_1)
        layout.addWidget(canvas_2)
        return tab

    # ==================== HISTORIAL Y GUARDADOS ====================

    def crear_pestana_historial(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        btn_refrescar = QPushButton("Actualizar Historial y Resultados")
        btn_refrescar.clicked.connect(self.actualizar_tablas_historial)
        layout.addWidget(btn_refrescar)

        layout.addWidget(QLabel("Historial de consultas (historial.csv):"))
        self.tabla_historial = QTableWidget()
        self.tabla_historial.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabla_historial.horizontalHeader().setDefaultSectionSize(220)
        layout.addWidget(self.tabla_historial)

        layout.addWidget(QLabel("Resultados guardados (resultados.json):"))
        self.tabla_json = QTableWidget()
        self.tabla_json.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabla_json.horizontalHeader().setDefaultSectionSize(240)
        layout.addWidget(self.tabla_json)

        self.actualizar_tablas_historial()
        return tab

    def actualizar_tablas_historial(self):
        historial = analisis.cargar_historial()
        columnas_hist = ["tipo", "consulta", "cantidad_resultados", "fecha_hora"]
        self.tabla_historial.setRowCount(len(historial))
        self.tabla_historial.setColumnCount(len(columnas_hist))
        self.tabla_historial.setHorizontalHeaderLabels(columnas_hist)

        for i, fila in enumerate(historial):
            for j, col in enumerate(columnas_hist):
                self.tabla_historial.setItem(i, j, QTableWidgetItem(str(fila.get(col, ""))))

        resultados = analisis.cargar_resultados()
        columnas_json = ["tipo", "consulta", "fecha", "detalle"]
        self.tabla_json.setRowCount(len(resultados))
        self.tabla_json.setColumnCount(len(columnas_json))
        self.tabla_json.setHorizontalHeaderLabels(columnas_json)

        for i, item in enumerate(resultados):
            res = item.get("resultado", "")
            detalle = f"{len(res)} registros" if isinstance(res, list) else str(res)
            valores = [item.get("tipo", ""), item.get("consulta", ""), item.get("fecha", ""), detalle]
            for j, val in enumerate(valores):
                self.tabla_json.setItem(i, j, QTableWidgetItem(str(val)))


# ==================== EJECUCIÓN ====================


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    app = QApplication(sys.argv)
    ventana = VentanaSpotiLab()
    ventana.show()
    sys.exit(app.exec_())))
