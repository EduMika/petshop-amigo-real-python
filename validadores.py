"""
Módulo: validadores.py
Paradigma: Imperativo / Estructurado (Semanas 11 y 12)
Responsabilidad: Sanitización de cadenas de texto, validación de formatos
(DNI, teléfono, correo, tarjetas bancarias) y evaluación de comandos con match-case.
"""


def normalizar_texto(texto: str) -> str:
    """Elimina espacios periféricos y aplica formato título limpio."""
    limpio = " ".join(texto.strip().split())
    if not limpio:
        raise ValueError("El campo de texto no puede estar vacío.")
    return limpio.title()


def validar_dni(dni: str) -> str:
    """Valida que el DNI peruano tenga exactamente 8 dígitos numéricos."""
    limpio = dni.strip()
    if not (limpio.isdigit() and len(limpio) == 8):
        raise ValueError("El DNI debe contener exactamente 8 dígitos numéricos.")
    return limpio


def validar_telefono_peru(telefono: str) -> str:
    """Valida celular peruano de 9 dígitos que inicie con '9'."""
    limpio = telefono.replace(" ", "").replace("-", "").strip()
    if not (limpio.isdigit() and len(limpio) == 9 and limpio.startswith("9")):
        raise ValueError("El teléfono debe tener 9 dígitos numéricos y empezar con 9.")
    return limpio


def validar_correo(correo: str) -> str:
    """Valida formato básico de correo electrónico sin espacios."""
    limpio = correo.strip().lower()
    if " " in limpio or "@" not in limpio or not (limpio.endswith(".com") or limpio.endswith(".pe")):
        raise ValueError("Correo electrónico inválido (debe contener '@' y terminar en .com o .pe).")
    return limpio


def procesar_tarjeta_pago(numero_raw: str) -> tuple:
    """
    Limpia, valida y enmascara un número de tarjeta de crédito/débito (16 dígitos).
    Retorna una tupla: (franquicia, numero_enmascarado).
    """
    limpia = numero_raw.replace(" ", "").replace("-", "").strip()
    if not limpia.isdigit():
        raise ValueError("Transacción rechazada: la tarjeta contiene caracteres no válidos.")
    if len(limpia) != 16:
        raise ValueError("Transacción rechazada: la tarjeta debe tener exactamente 16 dígitos.")

    primer_digito = limpia[0]
    match primer_digito:
        case "4":
            franquicia = "VISA"
        case "5":
            franquicia = "Mastercard"
        case "3":
            franquicia = "American Express"
        case _:
            franquicia = "Franquicia No Soportada"

    enmascarada = ("*" * 12) + limpia[-4:]
    return (franquicia, enmascarada)


def validar_sede(sede_input: str) -> str:
    """Aplica Structural Pattern Matching (match-case) para validar sedes oficiales."""
    match sede_input.strip().lower():
        case "carabayllo" | "car" | "sede norte":
            return "Carabayllo"
        case "callao" | "cal" | "sede oeste":
            return "Callao"
        case _:
            raise ValueError("Sede no reconocida. Sedes válidas: 'Carabayllo' o 'Callao'.")


def clasificar_urgencia_stock(insumo: str, cantidad: int) -> str:
    """Evalúa el estado del inventario mediante match-case con guardas (if)."""
    match (insumo, cantidad):
        case (nombre, c) if c == 0:
            return f"CRÍTICO (AGOTADO): {nombre} sin stock. Generar orden urgente."
        case (nombre, c) if 1 <= c <= 3:
            return f"ALERTA BAJA: {nombre} con {c} unidades. Programar reposición."
        case (nombre, c) if c > 3:
            return f"SALUDABLE: {nombre} ({c} unidades disponibles)."
        case _:
            return "ERROR: Cantidad negativa detectada."
