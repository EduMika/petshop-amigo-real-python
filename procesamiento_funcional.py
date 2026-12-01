"""
Módulo: procesamiento_funcional.py
Paradigma: Programación Funcional (Semana 14)
Responsabilidad: Transformaciones puras sin mutación de estado, funciones de
orden superior (filter, map, sorted + lambda), agrupaciones con defaultdict
y generadores (yield) para auditoría eficiente en memoria.
"""

from collections import defaultdict


def filtrar_por_criterio(registros: list, predicado) -> list:
    """Función de orden superior: filtra registros según una función lambda."""
    return list(filter(predicado, registros))


def ordenar_por_monto(registros: list, descendente: bool = True) -> list:
    """Ordena registros inmutables usando lambda sobre el total pagado."""
    return sorted(registros, key=lambda r: r.total_pagado, reverse=descendente)


def calcular_ingresos_por_servicio(registros: list) -> dict:
    """Agrupa ingresos totales por tipo de servicio usando defaultdict."""
    acumulador = defaultdict(float)
    for r in registros:
        acumulador[r.servicio] += r.total_pagado
    return {serv: round(monto, 2) for serv, monto in acumulador.items()}


def resumen_etiquetas_formateadas(registros: list) -> list:
    """Usa map() + lambda para transformar registros en resúmenes de una línea."""
    return list(
        map(
            lambda r: f"{r.codigo_cita} | {r.sede} | {r.especie}: {r.mascota} | {r.servicio} -> S/. {r.total_pagado:.2f}",
            registros,
        )
    )


def generador_auditoria_alertas(registros: list, umbral_alto: float = 100.0):
    """
    Función generadora (yield) que inspecciona un flujo de atenciones bajo demanda
    sin cargar todas las alertas simultáneamente en memoria.
    Detecta:
      - Calificaciones bajas (<= 3 estrellas) -> Alerta de Calidad
      - Tickets de alto valor (>= umbral_alto) -> Atención VIP
      - Descuentos elevados (> 15 soles) -> Revisión Comercial
    """
    for r in registros:
        if r.calificacion <= 3:
            yield (
                "CALIDAD",
                f"[{r.codigo_cita} - {r.sede}] Calificación baja ({r.calificacion}/5) "
                f"en {r.servicio} para {r.mascota} (Groomer: {r.groomer}).",
            )
        if r.total_pagado >= umbral_alto:
            yield (
                "TICKET_VIP",
                f"[{r.codigo_cita} - {r.sede}] Servicio de alto valor S/. {r.total_pagado:.2f} "
                f"({r.especie}: {r.mascota}, Cliente: {r.dueno}).",
            )
        if r.descuento > 15.0:
            yield (
                "DESCUENTO",
                f"[{r.codigo_cita} - {r.sede}] Descuento superior a S/. 15.00 "
                f"(S/. {r.descuento:.2f}) otorgado a {r.dueno}.",
            )


def calcular_promedio_flexible(*montos: float) -> float:
    """Demostración de *args para promediar una cantidad arbitraria de montos."""
    if not montos:
        return 0.0
    return round(sum(montos) / len(montos), 2)
