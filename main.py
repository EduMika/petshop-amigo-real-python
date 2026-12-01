"""
Módulo Principal: main.py
Sistema Multiparadigma de Gestión Estética e Inteligencia Operativa
Empresa: Pet Shop Amigo Real (Sedes Carabayllo y Callao)
"""

import os
import sys

from validadores import procesar_tarjeta_pago, validar_sede
from modelos import (
    Cliente,
    Groomer,
    Perro,
    Gato,
    SedePetShop,
    RepositorioCSV,
)
from procesamiento_funcional import (
    filtrar_por_criterio,
    ordenar_por_monto,
    calcular_ingresos_por_servicio,
    resumen_etiquetas_formateadas,
    generador_auditoria_alertas,
    calcular_promedio_flexible,
)
from analitica_datos import AnalizadorPetShop

RUTA_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos_historicos_amigo_real.csv")


def inicializar_sedes() -> dict:
    """Instancia las dos sedes oficiales de Pet Shop Amigo Real con sus groomers."""
    carabayllo = SedePetShop(
        "Carabayllo",
        "Av. Túpac Amaru Km 18.5, Carabayllo, Lima",
        {
            "shampoo_hipoalergenico": 14,
            "shampoo_medicado": 3,
            "acondicionador_felino": 2,
            "locion_deslanado": 5,
            "pipeta_antipulgas": 9,
        },
    )
    carabayllo.agregar_groomer(Groomer("45678912", "Valeria Ríos", "987111222", "Perro y Deslanado", "Carabayllo"))
    carabayllo.agregar_groomer(Groomer("48901234", "Camila Vega", "987333444", "Gato Antiestrés", "Carabayllo"))

    callao = SedePetShop(
        "Callao",
        "Av. Sáenz Peña 840, Callao",
        {
            "shampoo_hipoalergenico": 11,
            "shampoo_medicado": 6,
            "acondicionador_felino": 1,
            "locion_deslanado": 0,
            "pipeta_antipulgas": 7,
        },
    )
    callao.agregar_groomer(Groomer("41234567", "Renzo Paredes", "955666777", "Perro Razas Grandes", "Callao"))
    callao.agregar_groomer(Groomer("43219876", "Fiorella Cruz", "955888999", "Gato Pelaje Largo", "Callao"))

    return {"Carabayllo": carabayllo, "Callao": callao}


def flujo_registrar_cita(sedes: dict, repo: RepositorioCSV, correlativo: int) -> int:
    """Flujo interactivo de recepción con validación robusta de datos y pago."""
    print("\n--- REGISTRO DE NUEVA CITA DE ESTÉTICA (AMIGO REAL) ---")
    try:
        nombre_sede = validar_sede(input("Sede (Carabayllo / Callao): "))
        sede = sedes[nombre_sede]
        prefijo = "CAR" if nombre_sede == "Carabayllo" else "CAL"

        dni = input("DNI del cliente (8 dígitos): ")
        nombre_dueno = input("Nombre completo del cliente: ")
        telefono = input("Celular del cliente (9 dígitos, inicia en 9): ")
        correo = input("Correo electrónico (.com / .pe): ")
        es_vip = input("¿Es cliente frecuente VIP? (si/no): ").strip().lower() == "si"
        cliente = Cliente(dni, nombre_dueno, telefono, correo, frecuente=es_vip)

        especie = input("Especie de mascota (Perro / Gato): ").strip().lower()
        nombre_mascota = input("Nombre de la mascota: ")
        peso = float(input("Peso (kg): "))
        edad = int(input("Edad (años): "))

        if especie == "perro":
            raza = input("Raza del perro: ")
            deslanado = input("¿Requiere deslanado profundo? (si/no): ").strip().lower() == "si"
            mascota = Perro(nombre_mascota, cliente, peso, edad, raza, deslanado=deslanado)
        elif especie == "gato":
            pelo_largo = input("¿Es de pelo largo? (si/no): ").strip().lower() == "si"
            antiestres = input("¿Aplicar protocolo antiestrés? (si/no): ").strip().lower() == "si"
            mascota = Gato(nombre_mascota, cliente, peso, edad, pelo_largo=pelo_largo, antiestres=antiestres)
        else:
            raise ValueError("Especie inválida. Solo se atienden Perros y Gatos.")

        print("\nCatálogo de Servicios:")
        print("  [1] Baño Básico   [2] Baño Medicado   [3] Corte y Grooming   [4] Spa Completo")
        opciones_serv = {
            "1": "Baño Básico",
            "2": "Baño Medicado",
            "3": "Corte y Grooming",
            "4": "Spa Completo",
        }
        op_s = input("Seleccione servicio (1-4): ").strip()
        if op_s not in opciones_serv:
            raise ValueError("Opción de servicio no válida.")
        servicio = opciones_serv[op_s]

        print("\nMétodo de Pago: [1] Efectivo  [2] Yape/Plin  [3] Tarjeta Crédito/Débito")
        op_p = input("Seleccione pago (1-3): ").strip()
        if op_p == "3":
            num_tarjeta = input("Ingrese número de tarjeta (16 dígitos): ")
            franquicia, enmascarada = procesar_tarjeta_pago(num_tarjeta)
            metodo_pago = f"{franquicia} ({enmascarada})"
        elif op_p == "2":
            metodo_pago = "Yape/Plin"
        else:
            metodo_pago = "Efectivo"

        desc_manual = float(input("Descuento promocional adicional (%) [0 si no aplica]: "))
        calificacion = int(input("Calificación esperada / encuesta (1 a 5): "))

        codigo = f"{prefijo}-{correlativo:03d}"
        comprobante = sede.registrar_atencion(
            codigo_cita=codigo,
            mascota=mascota,
            tipo_servicio=servicio,
            metodo_pago=metodo_pago,
            descuento_manual_pct=desc_manual,
            calificacion=calificacion,
            repositorio=repo,
        )
        print(comprobante)
        print(f"Registro persistido correctamente en '{os.path.basename(RUTA_CSV)}'.")
        return correlativo + 1

    except (ValueError, RuntimeError) as err:
        print(f"\n[ERROR OPERATIVO] {err}")
        return correlativo


def flujo_auditoria_funcional(repo: RepositorioCSV):
    """Ejecuta el módulo funcional (filter, sorted, map, defaultdict y generador yield)."""
    registros = repo.cargar_todos()
    print("\n" + "=" * 70)
    print("   MÓDULO FUNCIONAL: FILTROS, AGRUPACIÓN Y AUDITORÍA CON YIELD")
    print("=" * 70)

    citas_carabayllo = filtrar_por_criterio(registros, lambda r: r.sede == "Carabayllo")
    citas_callao = filtrar_por_criterio(registros, lambda r: r.sede == "Callao")
    print(f"• Registros totales cargados : {len(registros)}")
    print(f"• Atenciones Carabayllo      : {len(citas_carabayllo)}")
    print(f"• Atenciones Callao          : {len(citas_callao)}")

    ingresos_serv = calcular_ingresos_por_servicio(registros)
    print("\n--- Ingresos acumulados por Servicio (defaultdict) ---")
    for serv, monto in ingresos_serv.items():
        print(f"  - {serv:<18}: S/. {monto:8.2f}")

    top_3 = ordenar_por_monto(registros, descendente=True)[:3]
    print("\n--- Top 3 Citas de Mayor Facturación (sorted + map + lambda) ---")
    for linea in resumen_etiquetas_formateadas(top_3):
        print(f"  * {linea}")

    promedio_top3 = calcular_promedio_flexible(*(r.total_pagado for r in top_3))
    print(f"  -> Promedio del Top 3 (*args): S/. {promedio_top3:.2f}")

    print("\n--- Flujo de Alertas de Auditoría bajo demanda (Generador yield) ---")
    contador = 0
    for categoria, mensaje in generador_auditoria_alertas(registros, umbral_alto=125.0):
        print(f"  [{categoria:<10}] {mensaje}")
        contador += 1
    print(f"Total de alertas emitidas por el generador: {contador}")


def flujo_dashboard_ciencia_datos():
    """Ejecuta el pipeline completo de Ciencia de Datos con NumPy y Pandas."""
    analizador = AnalizadorPetShop(RUTA_CSV)

    print("\n" + "=" * 75)
    print("   DASHBOARD DE CIENCIA DE DATOS: NUMPY + PANDAS (PET SHOP AMIGO REAL)")
    print("=" * 75)

    eda = analizador.diagnostico_exploratorio()
    print("\n[1] EXPLORACIÓN INICIAL DEL DATAFRAME (PANDAS)")
    print(f"  • Dimensiones      : {eda['dimensiones'][0]} filas x {eda['dimensiones'][1]} columnas")
    print(f"  • Valores nulos    : {eda['nulos_totales']}")
    print(f"  • Ticket Máx / Mín : S/. {eda['ticket_maximo']} / S/. {eda['ticket_minimo']} (Promedio: S/. {eda['ticket_promedio']})")
    print(f"  • Distribución     : {eda['conteo_especies']}")

    np_res = analizador.analisis_vectorial_numpy()
    print("\n[2] CÓMPUTO VECTORIALIZADO Y BROADCASTING (NUMPY)")
    print(f"  • Metadatos ndarray          : {np_res['ndarray_meta']}")
    print(f"  • Ingreso Total Consolidado  : S/. {np_res['ingreso_total']:.2f}")
    print(f"  • Desviación Estándar Ticket : S/. {np_res['desviacion_std_ticket']:.2f}")
    print(f"  • Tiempo Promedio Atención   : {np_res['tiempo_promedio_min']} min")
    print(f"  • Cita Máxima (argmax)       : {np_res['cita_maxima']}")
    print(f"  • Cita Mínima (argmin)       : {np_res['cita_minima']}")
    print(f"  • Segmentos (np.where)       : {np_res['segmentacion_where']}")
    print(f"  • Promedios por tercil (split): {np_res['promedios_por_tercil_split']}")
    print("  • Matriz Ingresos [Carabayllo, Callao] x [Perro, Gato]:")
    print(f"      Actual     : {np_res['matriz_actual_sede_especie']}")
    print(f"      Proyectada : {np_res['matriz_proyectada_broadcasting']}  (Broadcasting +12% Perro, +18% Gato)")

    consultas = analizador.consultas_indexacion_pandas()
    print("\n[3] INDEXACIÓN EXPLÍCITA (.loc) Y POSICIONAL (.iloc)")
    print(f"  • Registro puntual AR005 (.loc): {consultas['consulta_loc_AR005']}")
    print(f"  • Gatos atendidos en Callao con rating >= 4: {consultas['gatos_callao_count']} atenciones")
    print("\n  • Top 5 Atenciones más Rentables (Margen Estimado):")
    print(consultas["top_5_margen"].to_string())

    res_sede, res_sede_esp, res_groomer = analizador.split_apply_combine_reportes()
    print("\n[4] COMPARATIVA SPLIT-APPLY-COMBINE (GROUPBY PANDAS)")
    print("\n  --- Comparativa por Sede (Carabayllo vs Callao) ---")
    print(res_sede)
    print("\n  --- Desglose por Sede y Especie (Perros vs Gatos) ---")
    print(res_sede_esp)
    print("\n  --- Ranking de Rendimiento por Groomer ---")
    print(res_groomer)

    ruta_export = analizador.exportar_resumen_gerencial(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "resumen_gerencial_amigo_real.csv")
    )
    print(f"\nReporte enriquecido exportado exitosamente en: {os.path.basename(ruta_export)}")


def flujo_estado_inventarios(sedes: dict):
    """Muestra inventario, alertas clasificadas con match-case y permite reabastecer."""
    print("\n" + "=" * 70)
    print("   CONTROL DE INVENTARIO DE INSUMOS ESTÉTICOS POR SEDE")
    print("=" * 70)
    for nombre, sede in sedes.items():
        print(f"\nSede {nombre} — {sede.direccion}")
        for linea in sede.reporte_estado_inventario():
            print(f"  • {linea}")


def ejecutar_demostracion_completa(sedes: dict, repo: RepositorioCSV):
    """Demostración automática de todos los paradigmas sin requerir entrada manual."""
    print("\n>>> INICIANDO DEMOSTRACIÓN INTEGRAL PARA SUSTENTACIÓN <<<")
    c_demo = Cliente("71234567", "eduardo gomez", "987-654-321", "eduardo@amigoreal.pe", frecuente=True)
    p_demo = Perro("boby", c_demo, 16.5, 4, "beagle", deslanado=True)
    g_demo = Gato("pelusa", c_demo, 4.1, 2, pelo_largo=True, antiestres=True)

    franq, mask = procesar_tarjeta_pago("4556-7890-1234-5678")
    comp1 = sedes["Carabayllo"].registrar_atencion(
        "CAR-DEMO1", p_demo, "Corte y Grooming", metodo_pago=f"{franq} ({mask})", calificacion=5
    )
    comp2 = sedes["Callao"].registrar_atencion(
        "CAL-DEMO1", g_demo, "Spa Completo", metodo_pago="Yape", calificacion=5
    )
    print(comp1)
    print(comp2)
    print(f"\n[POO - Sobrecarga operador '+'] Suma combinada de ambos comprobantes: S/. {comp1 + comp2:.2f}")

    flujo_estado_inventarios(sedes)
    flujo_auditoria_funcional(repo)
    flujo_dashboard_ciencia_datos()


def main():
    sedes = inicializar_sedes()
    repo = RepositorioCSV(RUTA_CSV)
    correlativo = len(repo.cargar_todos()) + 1

    # Permite correr demostración directa desde terminal con: py main.py --demo
    if "--demo" in sys.argv:
        ejecutar_demostracion_completa(sedes, repo)
        return

    while True:
        print("\n" + "=" * 62)
        print("   PET SHOP AMIGO REAL — SISTEMA MULTIPARADIGMA (CARABAYLLO / CALLAO)")
        print("=" * 62)
        print("1. Registrar nueva cita de grooming (Perro / Gato)")
        print("2. Consultar estado de inventarios y alertas (Carabayllo y Callao)")
        print("3. Reabastecer insumo en una sede")
        print("4. Auditoría funcional y alertas con generador (yield)")
        print("5. Dashboard de Ciencia de Datos (NumPy + Pandas)")
        print("6. Ejecutar demostración completa de sustentación")
        print("7. Salir")

        opcion = input("Seleccione una opción (1-7): ").strip()

        if opcion == "1":
            correlativo = flujo_registrar_cita(sedes, repo, correlativo)
        elif opcion == "2":
            flujo_estado_inventarios(sedes)
        elif opcion == "3":
            try:
                nom_sede = validar_sede(input("Sede a reabastecer (Carabayllo / Callao): "))
                insumo = input("Nombre del insumo (ej. shampoo_medicado): ").strip().lower()
                cant = int(input("Cantidad a ingresar: "))
                sedes[nom_sede].reabastecer_insumo(insumo, cant)
                print(f"Stock actualizado en {nom_sede}: {sedes[nom_sede].inventario[insumo]} unidades.")
            except ValueError as e:
                print(f"Error: {e}")
        elif opcion == "4":
            flujo_auditoria_funcional(repo)
        elif opcion == "5":
            flujo_dashboard_ciencia_datos()
        elif opcion == "6":
            ejecutar_demostracion_completa(sedes, repo)
        elif opcion == "7":
            print("Cerrando sistema de Pet Shop Amigo Real. ¡Hasta pronto!")
            break
        else:
            print("Opción no válida. Elija un número entre 1 y 7.")


if __name__ == "__main__":
    main()
