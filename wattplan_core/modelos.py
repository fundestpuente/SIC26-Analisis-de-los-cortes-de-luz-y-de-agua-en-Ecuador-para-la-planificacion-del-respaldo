"""
Modelos de dominio de WattPlan.

Aquí viven las clases principales del proyecto (Capítulo 3 del curso:
funciones, clausuras y clases):

* ``Aparato``  -> un electrodoméstico con su potencia y hábitos de uso.
* ``Hogar``    -> el inventario de aparatos de una casa o negocio.
* ``TarifaEscalonada`` -> la tarifa residencial por bloques de consumo.

También incluye ``crear_calculadora_costo``, un ejemplo de *clausura*
que guarda en memoria (caché) los resultados ya calculados.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

from .algoritmos import busqueda_binaria_bloque, merge_sort

# Peso de cada prioridad. Se usa para ordenar y para el optimizador.
PRIORIDADES: dict[str, int] = {"Esencial": 3, "Importante": 2, "Prescindible": 1}

# Valor que aporta cada prioridad en el optimizador (mochila).
# Un aparato esencial vale mucho más que varios prescindibles juntos.
VALOR_PRIORIDAD: dict[str, int] = {"Esencial": 100, "Importante": 20, "Prescindible": 3}

DIAS_POR_MES = 30


@dataclass
class Aparato:
    """Un aparato eléctrico del hogar.

    Atributos
    ---------
    nombre: nombre visible (ej. "Refrigeradora").
    potencia_w: potencia nominal en vatios (dato de placa).
    horas_dia: horas de uso al día.
    cantidad: número de unidades iguales.
    prioridad: "Esencial", "Importante" o "Prescindible".
    factor_uso: fracción de la potencia nominal que consume en promedio.
        Ej.: una refrigeradora de 200 W consume 90 Wh cada hora porque el
        compresor se apaga y prende (factor 0.45). Fuente: tabla ENRE.
    factor_arranque: multiplicador del pico de arranque (motores ~3x).
    categoria: grupo para los gráficos (Cocina, Clima, etc.).
    """

    nombre: str
    potencia_w: float
    horas_dia: float
    cantidad: int = 1
    prioridad: str = "Importante"
    factor_uso: float = 1.0
    factor_arranque: float = 1.0
    categoria: str = "General"

    def __post_init__(self) -> None:
        # Validaciones básicas: evitan errores silenciosos en los cálculos.
        if not str(self.nombre).strip():
            raise ValueError("El aparato necesita un nombre.")
        if self.potencia_w < 0:
            raise ValueError(f"Potencia inválida para {self.nombre}.")
        if not 0 <= self.horas_dia <= 24:
            raise ValueError(f"Las horas de uso de {self.nombre} deben estar entre 0 y 24.")
        if self.cantidad < 0:
            raise ValueError(f"Cantidad inválida para {self.nombre}.")
        if self.prioridad not in PRIORIDADES:
            raise ValueError(f"Prioridad desconocida: {self.prioridad}")
        if not 0 < self.factor_uso <= 1:
            raise ValueError(f"El factor de uso de {self.nombre} debe estar entre 0 y 1.")
        self.cantidad = int(self.cantidad)

    # ----- Propiedades calculadas -----
    @property
    def potencia_total_w(self) -> float:
        """Potencia nominal de todas las unidades juntas (W)."""
        return self.potencia_w * self.cantidad

    @property
    def potencia_media_w(self) -> float:
        """Potencia promedio real considerando el ciclo de uso (W)."""
        return self.potencia_total_w * self.factor_uso

    @property
    def pico_arranque_w(self) -> float:
        """Potencia máxima en el instante de encendido (W)."""
        return self.potencia_total_w * self.factor_arranque

    @property
    def peso_prioridad(self) -> int:
        return PRIORIDADES[self.prioridad]

    # ----- Energía -----
    def energia_dia_wh(self) -> float:
        """Energía consumida en un día normal (Wh)."""
        return self.potencia_media_w * self.horas_dia

    def energia_mes_kwh(self, dias: int = DIAS_POR_MES) -> float:
        """Energía consumida en un mes (kWh)."""
        return self.energia_dia_wh() * dias / 1000

    def energia_en_corte_wh(self, horas_uso: float) -> float:
        """Energía que necesita si se usa ``horas_uso`` horas durante un corte."""
        return self.potencia_media_w * max(0.0, horas_uso)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, datos: dict) -> "Aparato":
        campos = {k: datos[k] for k in cls.__dataclass_fields__ if k in datos}
        return cls(**campos)


@dataclass
class Hogar:
    """Inventario de aparatos de un hogar o pequeño negocio."""

    nombre: str = "Mi hogar"
    aparatos: list[Aparato] = field(default_factory=list)

    def agregar(self, aparato: Aparato) -> None:
        self.aparatos.append(aparato)

    def quitar(self, nombre: str) -> bool:
        """Quita el primer aparato con ese nombre. Devuelve True si lo encontró."""
        for i, ap in enumerate(self.aparatos):
            if ap.nombre == nombre:
                del self.aparatos[i]
                return True
        return False

    def __len__(self) -> int:
        return len(self.aparatos)

    # ----- Totales -----
    def consumo_mensual_kwh(self) -> float:
        return sum(ap.energia_mes_kwh() for ap in self.aparatos)

    def consumo_diario_kwh(self) -> float:
        return sum(ap.energia_dia_wh() for ap in self.aparatos) / 1000

    def potencia_instalada_w(self) -> float:
        return sum(ap.potencia_total_w for ap in self.aparatos)

    # ----- Ordenamiento (usa nuestro merge sort, Capítulo 5) -----
    def ranking_consumo(self, descendente: bool = True) -> list[Aparato]:
        """Aparatos ordenados por consumo mensual."""
        return merge_sort(self.aparatos, clave=lambda a: a.energia_mes_kwh(), descendente=descendente)

    def ranking_prioridad(self) -> list[Aparato]:
        """Esenciales primero; dentro de cada prioridad, el de menor consumo primero."""
        return merge_sort(
            self.aparatos,
            clave=lambda a: (-a.peso_prioridad, a.potencia_media_w),
        )

    def consumo_por_categoria(self) -> dict[str, float]:
        """Suma el consumo mensual (kWh) por categoría usando un diccionario."""
        resumen: dict[str, float] = {}
        for ap in self.aparatos:
            resumen[ap.categoria] = resumen.get(ap.categoria, 0.0) + ap.energia_mes_kwh()
        return resumen

    def filtrar(self, prioridades: set[str]) -> list[Aparato]:
        return [ap for ap in self.aparatos if ap.prioridad in prioridades]


class TarifaEscalonada:
    """Tarifa residencial por bloques (pliego tarifario ARCONEL).

    Cada kWh se cobra al precio del bloque en el que cae. Ej.: con
    120 kWh, los primeros 50 kWh se pagan a USD 0.091, los siguientes
    50 a USD 0.093 y los últimos 20 a USD 0.095.
    """

    def __init__(self, bloques: list[tuple[float, float | None, float]], cargo_fijo: float = 0.0):
        # bloques: lista de (desde_kwh, hasta_kwh | None, precio_usd_kwh)
        if not bloques:
            raise ValueError("La tarifa necesita al menos un bloque.")
        self.bloques = sorted(bloques, key=lambda b: b[0])
        self.cargo_fijo = cargo_fijo
        self._limites = [b[0] for b in self.bloques]

    def precio_marginal(self, kwh: float) -> float:
        """Precio del kWh número ``kwh`` (búsqueda binaria del bloque)."""
        indice = busqueda_binaria_bloque(self._limites, kwh)
        return self.bloques[indice][2]

    def desglose(self, kwh: float) -> list[dict]:
        """Cuánto se paga en cada bloque."""
        filas = []
        restante = max(0.0, kwh)
        for desde, hasta, precio in self.bloques:
            if restante <= 0:
                break
            tamano = (hasta - desde) if hasta is not None else restante
            usado = min(restante, tamano)
            filas.append({"desde": desde, "hasta": hasta, "kwh": usado, "precio": precio, "subtotal": usado * precio})
            restante -= usado
        return filas

    def costo_energia(self, kwh: float) -> float:
        return sum(f["subtotal"] for f in self.desglose(kwh))

    def costo_total(self, kwh: float) -> float:
        return self.costo_energia(kwh) + self.cargo_fijo

    def precio_medio(self, kwh: float) -> float:
        return self.costo_energia(kwh) / kwh if kwh > 0 else self.bloques[0][2]


def crear_calculadora_costo(tarifa: TarifaEscalonada):
    """Devuelve una función que calcula el costo mensual y recuerda resultados.

    Es una **clausura**: la función interna ``calcular`` sigue teniendo
    acceso a ``tarifa`` y a ``cache`` aunque ``crear_calculadora_costo``
    ya haya terminado de ejecutarse.
    """
    cache: dict[float, float] = {}

    def calcular(kwh: float) -> float:
        clave = round(kwh, 2)
        if clave not in cache:
            cache[clave] = tarifa.costo_total(clave)
        return cache[clave]

    calcular.cache = cache  # permite ver cuántos cálculos se reutilizaron
    return calcular
