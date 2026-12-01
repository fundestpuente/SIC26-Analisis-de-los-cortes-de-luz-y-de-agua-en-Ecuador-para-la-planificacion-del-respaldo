"""
Optimizador: ¿qué aparatos conecto si mi batería no alcanza para todo?

Convierte cada unidad de cada aparato en un "objeto" de la mochila:
* peso  = energía que consume durante el corte (Wh)
* valor = importancia según su prioridad (VALOR_PRIORIDAD), repartida entre
  las unidades del mismo aparato: 8 focos esenciales valen lo mismo que
  1 refrigeradora esencial, así no "ganan" solo por ser muchos.

Luego compara dos estrategias: voraz (rápida) y programación dinámica
(óptima). Ambas vienen de ``algoritmos.py``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from time import perf_counter

from .algoritmos import mochila_01, seleccion_voraz
from .calculos import EFICIENCIA_INVERSOR, PROFUNDIDAD_DESCARGA
from .modelos import VALOR_PRIORIDAD, Aparato


@dataclass
class ResultadoPlan:
    metodo: str
    elegidos: list[tuple[Aparato, float]] = field(default_factory=list)  # (aparato unitario, horas)
    descartados: list[tuple[Aparato, float]] = field(default_factory=list)
    energia_usada_wh: float = 0.0
    energia_disponible_wh: float = 0.0
    valor: float = 0.0
    tiempo_ms: float = 0.0

    @property
    def porcentaje_uso(self) -> float:
        if self.energia_disponible_wh <= 0:
            return 0.0
        return 100 * self.energia_usada_wh / self.energia_disponible_wh


def _expandir(aparatos_horas: list[tuple[Aparato, float]], horas_corte: float) -> list[tuple[Aparato, float, float]]:
    """Separa '3 focos' en 3 objetos de 1 foco para poder elegir algunos.

    Devuelve (unidad, horas, valor_de_la_unidad).
    """
    unidades = []
    for ap, horas in aparatos_horas:
        for _ in range(ap.cantidad):
            unidad = Aparato(
                nombre=ap.nombre, potencia_w=ap.potencia_w, horas_dia=ap.horas_dia, cantidad=1,
                prioridad=ap.prioridad, factor_uso=ap.factor_uso, factor_arranque=ap.factor_arranque,
                categoria=ap.categoria,
            )
            valor = VALOR_PRIORIDAD[ap.prioridad] / ap.cantidad
            unidades.append((unidad, min(horas, horas_corte), valor))
    return unidades


def energia_util_wh(capacidad_wh: float, quimica: str) -> float:
    """Energía que realmente llega a los aparatos desde una batería."""
    return capacidad_wh * PROFUNDIDAD_DESCARGA.get(quimica, 0.8) * EFICIENCIA_INVERSOR


def optimizar(aparatos_horas: list[tuple[Aparato, float]], horas_corte: float, capacidad_wh: float,
              quimica: str = "Litio (LiFePO4)", metodo: str = "dinamica") -> ResultadoPlan:
    """Elige qué aparatos conectar para la batería indicada."""
    expandidas = _expandir(aparatos_horas, horas_corte)
    unidades = [(ap, h) for ap, h, _ in expandidas]
    pesos = [ap.energia_en_corte_wh(h) for ap, h in unidades]
    valores = [v for _, _, v in expandidas]
    disponible = energia_util_wh(capacidad_wh, quimica)

    inicio = perf_counter()
    if metodo == "voraz":
        valor, idx = seleccion_voraz(pesos, valores, disponible)
        nombre = "Voraz (greedy)"
    else:
        valor, idx = mochila_01(pesos, valores, disponible)
        nombre = "Programación dinámica"
    tiempo = (perf_counter() - inicio) * 1000

    conjunto = set(idx)
    elegidos = [unidades[i] for i in range(len(unidades)) if i in conjunto]
    descartados = [unidades[i] for i in range(len(unidades)) if i not in conjunto]
    usada = sum(pesos[i] for i in conjunto)
    return ResultadoPlan(nombre, elegidos, descartados, usada, disponible, valor, tiempo)


def agrupar(unidades: list[tuple[Aparato, float]]) -> list[dict]:
    """Vuelve a juntar las unidades por nombre para mostrarlas en tabla."""
    grupos: dict[str, dict] = {}
    for ap, horas in unidades:
        g = grupos.setdefault(ap.nombre, {"aparato": ap.nombre, "prioridad": ap.prioridad,
                                          "cantidad": 0, "horas": horas, "energia_wh": 0.0})
        g["cantidad"] += 1
        g["energia_wh"] += ap.energia_en_corte_wh(horas)
    return list(grupos.values())
