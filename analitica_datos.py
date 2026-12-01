"""
Módulo: analitica_datos.py
Paradigma: Procesamiento Declarativo y Ciencia de Datos (Semanas 16 y 17)
Responsabilidad: Pipeline analítico con NumPy (cómputo vectorializado y
broadcasting) y Pandas (exploración, .loc/.iloc, transformación y groupby)
para comparar las sedes Carabayllo y Callao de Pet Shop Amigo Real.
"""

import numpy as np
import pandas as pd


class AnalizadorPetShop:
    """Encapsula el pipeline de Ciencia de Datos sobre el historial de citas."""

    def __init__(self, ruta_csv: str):
        self.ruta_csv = ruta_csv
        self.df = pd.read_csv(ruta_csv)
        self._preparar_dataframe()

    def _preparar_dataframe(self):
        """Aplica limpieza, índices personalizados y columnas calculadas (Semana 17)."""
        if self.df.empty:
            return

        # Índice personalizado AR001, AR002, ..., AR0NN
        self.df.index = [f"AR{i:03d}" for i in range(1, len(self.df) + 1)]

        # Columnas derivadas vectorializadas
        self.df["subtotal_neto"] = (self.df["precio_base"] - self.df["descuento"]).round(2)
        self.df["ingreso_por_minuto"] = (self.df["total_pagado"] / self.df["duracion_min"]).round(2)
        # Costo operativo estimado (35% del precio base) y margen neto
        self.df["margen_estimado"] = (self.df["subtotal_neto"] - self.df["precio_base"] * 0.35).round(2)

    def diagnostico_exploratorio(self) -> dict:
        """Retorna exploración inicial (shape, nulos, tipos y Series estadísticas)."""
        filas, columnas = self.df.shape
        serie_totales = self.df["total_pagado"]
        serie_especies = self.df["especie"]

        return {
            "dimensiones": (filas, columnas),
            "nulos_totales": int(self.df.isnull().sum().sum()),
            "tipos_datos": self.df.dtypes.astype(str).to_dict(),
            "ticket_maximo": round(float(serie_totales.max()), 2),
            "ticket_minimo": round(float(serie_totales.min()), 2),
            "ticket_promedio": round(float(serie_totales.mean()), 2),
            "conteo_especies": serie_especies.value_counts().to_dict(),
        }

    def analisis_vectorial_numpy(self) -> dict:
        """
        Ejecuta operaciones de alto rendimiento con NumPy (Semana 16):
        - Metadatos ndarray (shape, dtype, itemsize)
        - Estadísticos ufuncs (sum, mean, std, argmax, argmin)
        - Máscaras booleanas y np.where()
        - Ordenación con np.argsort() y división de carga con np.array_split()
        - Broadcasting matricial para proyección de crecimiento en Carabayllo y Callao
        """
        totales = self.df["total_pagado"].to_numpy(dtype=np.float64)
        duraciones = self.df["duracion_min"].to_numpy(dtype=np.float64)
        codigos = self.df["codigo_cita"].to_numpy()
        sedes = self.df["sede"].to_numpy()

        # 1. Máscara booleana: citas de alto ticket (> S/. 90)
        mascara_vip = totales > 90.0
        citas_vip_codigos = codigos[mascara_vip].tolist()

        # 2. Clasificación vectorial con np.where
        segmentos = np.where(totales >= 90.0, "Premium", np.where(totales >= 65.0, "Estándar", "Básico"))
        conteo_segmentos = {
            "Premium": int(np.sum(segmentos == "Premium")),
            "Estándar": int(np.sum(segmentos == "Estándar")),
            "Básico": int(np.sum(segmentos == "Básico")),
        }

        # 3. Índice de mayor y menor ticket con argmax / argmin
        idx_max = int(np.argmax(totales))
        idx_min = int(np.argmin(totales))

        # 4. Ordenación por índice (argsort) y división en 3 lotes de auditoría (array_split)
        idx_orden = np.argsort(totales)
        totales_ordenados = totales[idx_orden]
        lotes = np.array_split(totales_ordenados, 3)
        promedios_lotes = [round(float(np.mean(lote)), 2) for lote in lotes]

        # 5. Broadcasting matricial (Semana 16):
        # Matriz 2x2: filas = [Carabayllo, Callao], columnas = [Perro, Gato]
        sede_especie_matriz = np.zeros((2, 2), dtype=np.float64)
        for i, sede_nom in enumerate(["Carabayllo", "Callao"]):
            for j, esp_nom in enumerate(["Perro", "Gato"]):
                mask = (sedes == sede_nom) & (self.df["especie"].to_numpy() == esp_nom)
                sede_especie_matriz[i, j] = np.sum(totales[mask])

        # Vector de proyección (+12% meta perros, +18% meta gatos) aplicado por Broadcasting
        factores_crecimiento = np.array([1.12, 1.18], dtype=np.float64)
        proyeccion_matriz = np.round(sede_especie_matriz * factores_crecimiento, 2)

        # 6. Demostración segura de slicing con .copy() para no alterar totales originales
        muestra_copia = totales[:5].copy()

        return {
            "ndarray_meta": {
                "shape": totales.shape,
                "dtype": str(totales.dtype),
                "itemsize_bytes": totales.itemsize,
                "ndim": totales.ndim,
            },
            "ingreso_total": round(float(np.sum(totales)), 2),
            "desviacion_std_ticket": round(float(np.std(totales)), 2),
            "tiempo_promedio_min": round(float(np.mean(duraciones)), 1),
            "cita_maxima": f"{codigos[idx_max]} ({sedes[idx_max]}) - S/. {totales[idx_max]:.2f}",
            "cita_minima": f"{codigos[idx_min]} ({sedes[idx_min]}) - S/. {totales[idx_min]:.2f}",
            "segmentacion_where": conteo_segmentos,
            "total_citas_vip": len(citas_vip_codigos),
            "promedios_por_tercil_split": promedios_lotes,
            "matriz_actual_sede_especie": np.round(sede_especie_matriz, 2).tolist(),
            "matriz_proyectada_broadcasting": proyeccion_matriz.tolist(),
            "muestra_segura_copy": np.round(muestra_copia, 2).tolist(),
        }

    def consultas_indexacion_pandas(self) -> dict:
        """Demuestra selección explícita con .loc y posicional con .iloc (Semana 17)."""
        cita_loc = self.df.loc["AR005", ["codigo_cita", "sede", "especie", "mascota", "servicio", "total_pagado"]].to_dict()
        bloque_iloc = self.df.iloc[0:5, [0, 2, 3, 4, 9, 14]]

        # Filtro compuesto: Gatos atendidos en Callao con calificación >= 4
        gatos_callao = self.df[(self.df["sede"] == "Callao") & (self.df["especie"] == "Gato") & (self.df["calificacion"] >= 4)]
        top_5_margen = self.df.sort_values(by="margen_estimado", ascending=False).head(5)[
            ["codigo_cita", "sede", "especie", "mascota", "servicio", "total_pagado", "margen_estimado"]
        ]

        return {
            "consulta_loc_AR005": cita_loc,
            "bloque_iloc_5": bloque_iloc,
            "gatos_callao_count": len(gatos_callao),
            "top_5_margen": top_5_margen,
        }

    def split_apply_combine_reportes(self) -> tuple:
        """Aplica el paradigma Split-Apply-Combine (groupby) por sede, especie y groomer."""
        resumen_sede = (
            self.df.groupby("sede")
            .agg(
                total_citas=("codigo_cita", "count"),
                ingresos_totales=("total_pagado", "sum"),
                margen_total=("margen_estimado", "sum"),
                ticket_promedio=("total_pagado", "mean"),
                calificacion_media=("calificacion", "mean"),
            )
            .round(2)
        )

        resumen_sede_especie = (
            self.df.groupby(["sede", "especie"])
            .agg(
                atenciones=("codigo_cita", "count"),
                recaudado=("total_pagado", "sum"),
                ingreso_por_min=("ingreso_por_minuto", "mean"),
            )
            .round(2)
        )

        resumen_groomer = (
            self.df.groupby(["sede", "groomer"])
            .agg(
                servicios_realizados=("codigo_cita", "count"),
                ingresos_generados=("total_pagado", "sum"),
                rating_promedio=("calificacion", "mean"),
            )
            .round(2)
            .sort_values(by="ingresos_generados", ascending=False)
        )

        return resumen_sede, resumen_sede_especie, resumen_groomer

    def exportar_resumen_gerencial(self, ruta_salida: str = "resumen_gerencial_amigo_real.csv"):
        """Exporta el DataFrame enriquecido con columnas derivadas a CSV."""
        self.df.to_csv(ruta_salida, index=True)
        return ruta_salida
