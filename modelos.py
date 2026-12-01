"""
Módulo: modelos.py
Paradigma: Programación Orientada a Objetos (Semana 15) + Estructuras de Datos (Semana 14)
Responsabilidad: Jerarquía de clases del dominio de Pet Shop Amigo Real
(Carabayllo y Callao), encapsulamiento, polimorfismo y persistencia CSV.
"""

from abc import ABC, abstractmethod
from collections import namedtuple
from datetime import datetime
import csv
import os

from validadores import (
    normalizar_texto,
    validar_dni,
    validar_telefono_peru,
    validar_correo,
    validar_sede,
    clasificar_urgencia_stock,
)

# Estructura inmutable (namedtuple) para registros históricos de citas
RegistroCita = namedtuple(
    "RegistroCita",
    [
        "codigo_cita",
        "fecha",
        "sede",
        "especie",
        "mascota",
        "raza_o_pelaje",
        "peso_kg",
        "dueno",
        "groomer",
        "servicio",
        "duracion_min",
        "precio_base",
        "descuento",
        "igv",
        "total_pagado",
        "metodo_pago",
        "calificacion",
    ],
)


# ==============================================================================
# INTERFAZ ABSTRACTA DE PERSISTENCIA (Semana 15: ABC + @abstractmethod)
# ==============================================================================
class IRepositorioDatos(ABC):
    """Interfaz pura que define el contrato de persistencia del sistema."""

    @abstractmethod
    def guardar_registro(self, registro: RegistroCita) -> bool:
        pass

    @abstractmethod
    def cargar_todos(self) -> list:
        pass


class RepositorioCSV(IRepositorioDatos):
    """Implementación concreta para almacenamiento tabular en archivo CSV."""

    def __init__(self, ruta_archivo: str):
        self._ruta_archivo = ruta_archivo

    def guardar_registro(self, registro: RegistroCita) -> bool:
        archivo_existe = os.path.exists(self._ruta_archivo)
        with open(self._ruta_archivo, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if not archivo_existe:
                writer.writerow(RegistroCita._fields)
            writer.writerow(list(registro))
        return True

    def cargar_todos(self) -> list:
        registros = []
        if not os.path.exists(self._ruta_archivo):
            return registros
        with open(self._ruta_archivo, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                registros.append(
                    RegistroCita(
                        codigo_cita=row["codigo_cita"],
                        fecha=row["fecha"],
                        sede=row["sede"],
                        especie=row["especie"],
                        mascota=row["mascota"],
                        raza_o_pelaje=row["raza_o_pelaje"],
                        peso_kg=float(row["peso_kg"]),
                        dueno=row["dueno"],
                        groomer=row["groomer"],
                        servicio=row["servicio"],
                        duracion_min=int(row["duracion_min"]),
                        precio_base=float(row["precio_base"]),
                        descuento=float(row["descuento"]),
                        igv=float(row["igv"]),
                        total_pagado=float(row["total_pagado"]),
                        metodo_pago=row["metodo_pago"],
                        calificacion=int(row["calificacion"]),
                    )
                )
        return registros


# ==============================================================================
# JERARQUÍA DE PERSONAS (HERENCIA Y ENCAPSULAMIENTO)
# ==============================================================================
class Persona:
    """Superclase base para clientes y personal técnico de Pet Shop Amigo Real."""

    def __init__(self, dni: str, nombre: str, telefono: str):
        self.__dni = validar_dni(dni)
        self.nombre = normalizar_texto(nombre)
        self._telefono = validar_telefono_peru(telefono)

    @property
    def dni(self) -> str:
        return self.__dni

    @property
    def telefono(self) -> str:
        return self._telefono

    @telefono.setter
    def telefono(self, nuevo_tel: str):
        self._telefono = validar_telefono_peru(nuevo_tel)

    def obtener_credencial(self) -> str:
        return f"DNI: {self.__dni} | {self.nombre} | Tel: {self._telefono}"


class Cliente(Persona):
    """Subclase que representa al propietario de una o más mascotas."""

    def __init__(self, dni: str, nombre: str, telefono: str, correo: str, frecuente: bool = False):
        super().__init__(dni, nombre, telefono)
        self.correo = validar_correo(correo)
        self.frecuente = frecuente

    def obtener_credencial(self) -> str:
        etiqueta = "CLIENTE VIP" if self.frecuente else "CLIENTE REGULAR"
        return f"[{etiqueta}] {super().obtener_credencial()} | Correo: {self.correo}"


class Groomer(Persona):
    """Subclase que representa a los especialistas en estética canina y felina."""

    def __init__(self, dni: str, nombre: str, telefono: str, especialidad: str, sede_asignada: str):
        super().__init__(dni, nombre, telefono)
        self.especialidad = normalizar_texto(especialidad)
        self.sede_asignada = validar_sede(sede_asignada)

    def obtener_credencial(self) -> str:
        return f"[GROOMER - {self.sede_asignada.upper()}] {super().obtener_credencial()} | Esp: {self.especialidad}"


# ==============================================================================
# JERARQUÍA DE MASCOTAS (CLASE ABSTRACTA + POLIMORFISMO + @classmethod)
# ==============================================================================
class Mascota(ABC):
    """Clase abstracta base para mascotas atendidas en Pet Shop Amigo Real."""

    tarifa_igv = 0.18  # Atributo de clase compartido

    def __init__(self, nombre: str, cliente: Cliente, peso_kg: float, edad_anios: int):
        self.nombre = normalizar_texto(nombre)
        self.cliente = cliente
        self.__peso_kg = 0.0
        self.peso_kg = peso_kg  # Validado vía setter
        self.__edad_anios = 0
        self.edad_anios = edad_anios

    @property
    def peso_kg(self) -> float:
        return self.__peso_kg

    @peso_kg.setter
    def peso_kg(self, valor: float):
        if valor <= 0 or valor > 90:
            raise ValueError("El peso debe estar en el rango válido de (0, 90] kg.")
        self.__peso_kg = float(valor)

    @property
    def edad_anios(self) -> int:
        return self.__edad_anios

    @edad_anios.setter
    def edad_anios(self, valor: int):
        if valor < 0 or valor > 25:
            raise ValueError("La edad debe estar entre 0 y 25 años.")
        self.__edad_anios = int(valor)

    @abstractmethod
    def obtener_especie(self) -> str:
        pass

    @abstractmethod
    def detalle_caracteristica(self) -> str:
        pass

    @abstractmethod
    def calcular_servicio(self, tipo_servicio: str) -> tuple:
        """Retorna (precio_base, duracion_minutos) según las reglas de cada especie."""
        pass

    def ficha_medica_estetica(self) -> str:
        return (
            f"[{self.obtener_especie().upper()}] {self.nombre} | {self.detalle_caracteristica()} "
            f"| Peso: {self.peso_kg:.1f} kg | Edad: {self.edad_anios} año(s) | Dueño: {self.cliente.nombre}"
        )


class Perro(Mascota):
    """Subclase especializada en estética canina según tamaño y deslanado."""

    def __init__(self, nombre: str, cliente: Cliente, peso_kg: float, edad_anios: int, raza: str, deslanado: bool = False):
        super().__init__(nombre, cliente, peso_kg, edad_anios)
        self.raza = normalizar_texto(raza)
        self.deslanado = deslanado

    def obtener_especie(self) -> str:
        return "Perro"

    def clasificar_tamano(self) -> str:
        if self.peso_kg < 10:
            return "Pequeño"
        elif self.peso_kg <= 25:
            return "Mediano"
        return "Grande"

    def detalle_caracteristica(self) -> str:
        extra = " + Deslanado" if self.deslanado else ""
        return f"Raza: {self.raza} ({self.clasificar_tamano()}{extra})"

    def calcular_servicio(self, tipo_servicio: str) -> tuple:
        recargo_tamano = {"Pequeño": 0.0, "Mediano": 18.0, "Grande": 35.0}[self.clasificar_tamano()]
        recargo_deslanado = 15.0 if self.deslanado else 0.0

        match tipo_servicio:
            case "Baño Básico":
                return (38.0 + recargo_tamano + recargo_deslanado, 45)
            case "Baño Medicado":
                return (55.0 + recargo_tamano + recargo_deslanado, 60)
            case "Corte y Grooming":
                return (70.0 + recargo_tamano + recargo_deslanado, 90)
            case "Spa Completo":
                return (95.0 + recargo_tamano + recargo_deslanado, 110)
            case _:
                raise ValueError(f"Servicio '{tipo_servicio}' no disponible para perros.")


class Gato(Mascota):
    """Subclase especializada en estética felina con protocolo antiestrés."""

    def __init__(self, nombre: str, cliente: Cliente, peso_kg: float, edad_anios: int, pelo_largo: bool = False, antiestres: bool = True):
        super().__init__(nombre, cliente, peso_kg, edad_anios)
        self.pelo_largo = pelo_largo
        self.antiestres = antiestres

    def obtener_especie(self) -> str:
        return "Gato"

    def detalle_caracteristica(self) -> str:
        pelaje = "Pelo Largo" if self.pelo_largo else "Pelo Corto"
        prot = "Protocolo Antiestrés" if self.antiestres else "Estándar"
        return f"{pelaje} ({prot})"

    def calcular_servicio(self, tipo_servicio: str) -> tuple:
        recargo_pelaje = 14.0 if self.pelo_largo else 0.0
        recargo_manejo = 8.0 if self.antiestres else 0.0

        match tipo_servicio:
            case "Baño Básico":
                return (42.0 + recargo_pelaje + recargo_manejo, 50)
            case "Baño Medicado":
                return (58.0 + recargo_pelaje + recargo_manejo, 65)
            case "Corte y Grooming":
                return (75.0 + recargo_pelaje + recargo_manejo, 85)
            case "Spa Completo":
                return (98.0 + recargo_pelaje + recargo_manejo, 100)
            case _:
                raise ValueError(f"Servicio '{tipo_servicio}' no disponible para gatos.")


# ==============================================================================
# COMPROBANTE CON SOBRECARGA DE OPERADORES (__add__, __str__)
# ==============================================================================
class ComprobanteAtencion:
    """Encapsula un comprobante de atención con sobrecarga de '+' para sumar totales."""

    def __init__(self, registro: RegistroCita):
        self.registro = registro

    def __add__(self, otro):
        """Permite sumar comprobantes o acumular montos totales directamente."""
        if isinstance(otro, ComprobanteAtencion):
            return round(self.registro.total_pagado + otro.registro.total_pagado, 2)
        if isinstance(otro, (int, float)):
            return round(self.registro.total_pagado + otro, 2)
        return NotImplemented

    def __str__(self) -> str:
        r = self.registro
        return (
            f"\n{'=' * 62}\n"
            f"   PET SHOP AMIGO REAL - SEDE {r.sede.upper()}\n"
            f"{'=' * 62}\n"
            f"Código Cita : {r.codigo_cita} | Fecha: {r.fecha}\n"
            f"Mascota     : {r.mascota} ({r.especie} - {r.raza_o_pelaje}, {r.peso_kg:.1f} kg)\n"
            f"Cliente     : {r.dueno}\n"
            f"Groomer     : {r.groomer}\n"
            f"Servicio    : {r.servicio} ({r.duracion_min} min)\n"
            f"Pago        : {r.metodo_pago} | Calificación: {r.calificacion}/5\n"
            f"{'-' * 62}\n"
            f"Precio Base : S/. {r.precio_base:8.2f}\n"
            f"Descuento   : S/. {r.descuento:8.2f}\n"
            f"IGV (18%)   : S/. {r.igv:8.2f}\n"
            f"TOTAL PAGAR : S/. {r.total_pagado:8.2f}\n"
            f"{'=' * 62}"
        )


# ==============================================================================
# SEDE PET SHOP (GESTIÓN DE INVENTARIO, EQUIPO Y CITAS)
# ==============================================================================
class SedePetShop:
    """Administra el inventario de insumos, groomers y citas de una sucursal."""

    def __init__(self, nombre_sede: str, direccion: str, inventario_inicial: dict = None):
        self.nombre_sede = validar_sede(nombre_sede)
        self.direccion = direccion
        self._groomers = []
        self._inventario = (
            dict(inventario_inicial)
            if inventario_inicial
            else {
                "shampoo_hipoalergenico": 15,
                "shampoo_medicado": 5,
                "acondicionador_felino": 4,
                "locion_deslanado": 6,
                "pipeta_antipulgas": 8,
            }
        )
        self._comprobantes = []

    def agregar_groomer(self, groomer: Groomer):
        self._groomers.append(groomer)

    def obtener_groomer_disponible(self, especie: str) -> Groomer:
        for g in self._groomers:
            if especie.lower() in g.especialidad.lower():
                return g
        return self._groomers[0] if self._groomers else None

    def reabastecer_insumo(self, insumo: str, cantidad: int):
        if cantidad <= 0:
            raise ValueError("La cantidad de reposición debe ser positiva.")
        self._inventario[insumo] = self._inventario.get(insumo, 0) + cantidad

    def _consumir_insumos(self, mascota: Mascota, tipo_servicio: str):
        if tipo_servicio == "Baño Medicado":
            clave_shampoo = "shampoo_medicado"
        else:
            clave_shampoo = "shampoo_hipoalergenico"

        if self._inventario.get(clave_shampoo, 0) <= 0:
            raise RuntimeError(f"Stock agotado de '{clave_shampoo}' en sede {self.nombre_sede}.")
        self._inventario[clave_shampoo] -= 1

        if isinstance(mascota, Gato) and self._inventario.get("acondicionador_felino", 0) > 0:
            self._inventario["acondicionador_felino"] -= 1
        elif isinstance(mascota, Perro) and mascota.deslanado and self._inventario.get("locion_deslanado", 0) > 0:
            self._inventario["locion_deslanado"] -= 1

    def registrar_atencion(
        self,
        codigo_cita: str,
        mascota: Mascota,
        tipo_servicio: str,
        metodo_pago: str = "Efectivo",
        descuento_manual_pct: float = 0.0,
        calificacion: int = 5,
        repositorio: IRepositorioDatos = None,
    ) -> ComprobanteAtencion:
        # Polimorfismo: invoca el método especializado de Perro o Gato
        precio_base, duracion = mascota.calcular_servicio(tipo_servicio)

        # Beneficio automático: +10% adicional si es cliente frecuente VIP (tope 25%)
        desc_vip = 10.0 if mascota.cliente.frecuente else 0.0
        desc_total_pct = min(descuento_manual_pct + desc_vip, 25.0)

        descuento_monto = precio_base * (desc_total_pct / 100.0)
        subtotal = precio_base - descuento_monto
        igv = subtotal * Mascota.tarifa_igv
        total_pagar = subtotal + igv

        # Descuento de insumos del inventario local
        self._consumir_insumos(mascota, tipo_servicio)

        groomer_obj = self.obtener_groomer_disponible(mascota.obtener_especie())
        nombre_groomer = groomer_obj.nombre if groomer_obj else "Staff General"

        registro = RegistroCita(
            codigo_cita=codigo_cita.strip().upper(),
            fecha=datetime.now().strftime("%Y-%m-%d"),
            sede=self.nombre_sede,
            especie=mascota.obtener_especie(),
            mascota=mascota.nombre,
            raza_o_pelaje=mascota.detalle_caracteristica(),
            peso_kg=round(mascota.peso_kg, 2),
            dueno=mascota.cliente.nombre,
            groomer=nombre_groomer,
            servicio=tipo_servicio,
            duracion_min=duracion,
            precio_base=round(precio_base, 2),
            descuento=round(descuento_monto, 2),
            igv=round(igv, 2),
            total_pagado=round(total_pagar, 2),
            metodo_pago=metodo_pago,
            calificacion=max(1, min(5, int(calificacion))),
        )

        comprobante = ComprobanteAtencion(registro)
        self._comprobantes.append(comprobante)

        if repositorio is not None:
            repositorio.guardar_registro(registro)

        return comprobante

    def reporte_estado_inventario(self) -> list:
        """Retorna diagnósticos por insumo usando match-case del módulo validadores."""
        return [
            clasificar_urgencia_stock(insumo, cant)
            for insumo, cant in self._inventario.items()
        ]

    @property
    def inventario(self) -> dict:
        return dict(self._inventario)

    @property
    def comprobantes(self) -> list:
        return list(self._comprobantes)
