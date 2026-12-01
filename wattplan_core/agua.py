"""
Módulo de AGUA: cuánta agua guardar para un corte y en qué usarla primero.

Datos de referencia (ver datos/app/agua_niveles.csv y datos/app/agua_usos.csv):
* Proyecto Esfera: 7.5 a 15 L por persona al día para sobrevivir en emergencias.
* OMS: 20 L es el mínimo aceptable; 50 a 100 L cubren las necesidades básicas.
* Epmaps (Quito): dotación de 160 L por habitante al día.

Temas del curso que aplica: clases (Cap. 3), diccionarios y listas (Cap. 4),
ordenamiento (Cap. 5), mochila 0/1 (Cap. 6) y pandas (Cap. 7).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import pandas as pd

from .algoritmos import merge_sort, mochila_01, seleccion_voraz
from .modelos import VALOR_PRIORIDAD

LITROS_BIDON = 20        # botellón/bidón de 20 litros
LITROS_M3 = 1000          # 1 metro cúbico = 1000 litros


@dataclass(frozen=True)
class Uso:
    """Un uso del agua (beber, cocinar...) con su cantidad diaria por persona."""

    id: str
    nombre: str
    litros_persona_dia: float
    prioridad: str
    icono: str = "💧"


@dataclass
class ReservaAgua:
    """Reserva de agua que necesita un hogar para un corte.

    personas: cuántas personas viven en casa.
    dias: cuántos días (puede ser fracción: 0.5 = 12 horas) dura el corte.
    litros_persona_dia: nivel elegido (15, 20, 50, 100, 160...).
    """

    personas: int
    dias: float
    litros_persona_dia: float
    margen: float = 0.10  # 10 % extra por derrames y evaporación

    def __post_init__(self) -> None:
        if self.personas < 1:
            raise ValueError("Debe haber al menos una persona.")
        if self.dias <= 0:
            raise ValueError("El corte debe durar más de cero días.")
        if self.litros_persona_dia <= 0:
            raise ValueError("Los litros por persona deben ser positivos.")

    @property
    def litros_diarios(self) -> float:
        return self.personas * self.litros_persona_dia

    @property
    def litros_totales(self) -> float:
        return self.litros_diarios * self.dias * (1 + self.margen)

    @property
    def bidones(self) -> int:
        """Bidones de 20 L necesarios (siempre redondeado hacia arriba)."""
        return math.ceil(self.litros_totales / LITROS_BIDON)

    @property
    def metros_cubicos(self) -> float:
        return self.litros_totales / LITROS_M3

    def dias_que_alcanza(self, litros_guardados: float) -> float:
        """Cuántos días dura una cantidad de agua con este nivel de consumo."""
        return max(0.0, litros_guardados) / self.litros_diarios


def crear_usos(df: pd.DataFrame) -> list[Uso]:
    return [Uso(r.id, r.uso, float(r.litros_persona_dia), r.prioridad, r.icono) for r in df.itertuples()]


def reparto_por_uso(usos: list[Uso], litros_persona_dia: float) -> list[dict]:
    """Reparte el nivel elegido entre los usos, empezando por los más importantes.

    Ej.: con 15 L/día se cubre beber (3), cocinar (4.5), higiene (4) y una parte de ropa.
    """
    restante = litros_persona_dia
    orden = merge_sort(usos, clave=lambda u: (-VALOR_PRIORIDAD[u.prioridad], u.litros_persona_dia))
    filas = []
    for u in orden:
        cubierto = min(u.litros_persona_dia, max(0.0, restante))
        restante -= cubierto
        filas.append({"uso": u.nombre, "icono": u.icono, "prioridad": u.prioridad, "necesario": u.litros_persona_dia,
                      "cubierto": cubierto, "porcentaje": 100 * cubierto / u.litros_persona_dia})
    if restante > 0:
        filas.append({"uso": "Otros usos (limpieza, plantas...)", "icono": "🧽", "prioridad": "Prescindible",
                      "necesario": restante, "cubierto": restante, "porcentaje": 100.0})
    return filas


@dataclass
class PlanAgua:
    metodo: str
    cubiertos: list[tuple[Uso, int]] = field(default_factory=list)  # (uso, día)
    no_cubiertos: list[tuple[Uso, int]] = field(default_factory=list)
    litros_usados: float = 0.0
    litros_disponibles: float = 0.0
    valor: float = 0.0

    def resumen(self) -> pd.DataFrame:
        filas = {}
        for uso, _ in self.cubiertos:
            f = filas.setdefault(uso.nombre, {"uso": uso.nombre, "icono": uso.icono, "prioridad": uso.prioridad,
                                              "dias_cubiertos": 0})
            f["dias_cubiertos"] += 1
        return pd.DataFrame(list(filas.values()))


def priorizar_reserva(usos: list[Uso], personas: int, dias: int, litros_guardados: float,
                      metodo: str = "dinamica") -> PlanAgua:
    """Si el agua guardada no alcanza para todo, ¿qué cubrir cada día?

    Problema de la mochila: cada (uso, día) pesa ``litros × personas`` y vale
    según su prioridad. Beber y cocinar siempre van primero.
    """
    objetos = [(u, d) for d in range(1, max(1, int(dias)) + 1) for u in usos]
    pesos = [u.litros_persona_dia * personas for u, _ in objetos]
    valores = [VALOR_PRIORIDAD[u.prioridad] for u, _ in objetos]
    if metodo == "voraz":
        valor, idx = seleccion_voraz(pesos, valores, litros_guardados)
        nombre = "Voraz (greedy)"
    else:
        valor, idx = mochila_01(pesos, valores, litros_guardados, resolucion=1.0)
        nombre = "Programación dinámica"
    elegidos = set(idx)
    return PlanAgua(
        nombre,
        [objetos[i] for i in range(len(objetos)) if i in elegidos],
        [objetos[i] for i in range(len(objetos)) if i not in elegidos],
        sum(pesos[i] for i in elegidos), litros_guardados, valor,
    )


def simular_tanque(litros_iniciales: float, personas: int, litros_persona_dia: float, dias: float,
                   paso_horas: int = 6) -> pd.DataFrame:
    """Nivel del tanque a lo largo del corte (consumo parejo durante el día)."""
    consumo_hora = personas * litros_persona_dia / 24
    filas = []
    pasos = int(math.ceil(dias * 24 / paso_horas))
    for k in range(pasos + 1):
        hora = min(k * paso_horas, dias * 24)
        restante = max(0.0, litros_iniciales - consumo_hora * hora)
        filas.append({"hora": hora, "dia": hora / 24, "litros": restante,
                      "porcentaje": 100 * restante / litros_iniciales if litros_iniciales else 0.0})
    return pd.DataFrame(filas)


def resumen_cortes_agua(df: pd.DataFrame) -> dict:
    """Estadística de la cronología de cortes de agua (pandas)."""
    return {
        "eventos": int(len(df)),
        "ciudades": int(df["ciudad"].str.split(" y ").explode().nunique()),
        "por_causa": df["causa"].value_counts().to_dict(),
        "por_anio": df["fecha"].dt.year.value_counts().sort_index().to_dict(),
        "por_apagon_pct": float(100 * (df["causa"] == "Apagón").mean()),
    }
