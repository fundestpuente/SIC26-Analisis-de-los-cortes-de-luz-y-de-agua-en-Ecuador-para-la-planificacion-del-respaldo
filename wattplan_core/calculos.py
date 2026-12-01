"""
Cálculos de energía para planificar el respaldo durante un corte de luz.

Todos los supuestos técnicos están como constantes con su explicación,
y la interfaz permite cambiarlos.
"""

from __future__ import annotations

from dataclasses import dataclass

from .modelos import Aparato

# --- Supuestos técnicos (editables en la app) -------------------------------
# Eficiencia del inversor: la ficha de un inversor de onda senoidal de
# 1000 W (Renogy) indica >92 % pico y >87 % a plena carga -> usamos 90 %.
EFICIENCIA_INVERSOR = 0.90
# Fracción de la batería que se puede usar sin dañarla.
PROFUNDIDAD_DESCARGA = {"Litio (LiFePO4)": 0.80, "Plomo-ácido (AGM/gel)": 0.50}
# Margen de seguridad sobre la energía calculada.
MARGEN_SEGURIDAD = 1.15
# El inversor debe tener 25 % más de potencia que la carga continua.
FACTOR_INVERSOR = 1.25
# Eficiencia al recargar la batería desde la red.
EFICIENCIA_CARGA = 0.90

LITROS_POR_GALON = 3.785411784

# Modelo de consumo de un generador a gasolina, calibrado con la ficha
# técnica de un generador de 2500 W (Hyundai 82HYG4050E):
# 1,03 L/h al 50 % de carga y 1,72 L/h al 100 % de carga.
_GEN_REF_W = 2500
_GEN_A = 0.34   # L/h (parte fija)
_GEN_B = 1.38   # L/h por unidad de carga
_GEN_CARGA_MIN = 0.25  # por debajo de 25 % el consumo casi no baja


@dataclass
class RequerimientoRespaldo:
    """Lo que necesita un hogar para aguantar un corte."""

    horas_corte: float
    energia_wh: float          # energía que consumen los aparatos elegidos
    potencia_continua_w: float  # suma de potencias nominales encendidas a la vez
    pico_arranque_w: float      # peor caso de arranque
    potencia_media_w: float     # potencia promedio durante el corte

    @property
    def energia_kwh(self) -> float:
        return self.energia_wh / 1000


def requerimiento(aparatos_horas: list[tuple[Aparato, float]], horas_corte: float) -> RequerimientoRespaldo:
    """Calcula energía y potencia necesarias.

    ``aparatos_horas`` es una lista de (aparato, horas_que_se_usa_durante_el_corte).
    """
    energia = sum(ap.energia_en_corte_wh(min(h, horas_corte)) for ap, h in aparatos_horas)
    continua = sum(ap.potencia_total_w for ap, _ in aparatos_horas)
    # Pico: todos encendidos + el arranque extra del motor más exigente.
    extra_arranque = max((ap.pico_arranque_w - ap.potencia_total_w for ap, _ in aparatos_horas), default=0.0)
    pico = continua + max(0.0, extra_arranque)
    media = energia / horas_corte if horas_corte > 0 else 0.0
    return RequerimientoRespaldo(horas_corte, energia, continua, pico, media)


def bateria_necesaria_wh(energia_wh: float, quimica: str = "Litio (LiFePO4)",
                         eficiencia_inversor: float = EFICIENCIA_INVERSOR,
                         margen: float = MARGEN_SEGURIDAD) -> float:
    """Capacidad nominal de batería (Wh) para entregar ``energia_wh`` a los aparatos."""
    dod = PROFUNDIDAD_DESCARGA.get(quimica, 0.8)
    return energia_wh * margen / (eficiencia_inversor * dod)


def potencia_inversor_w(req: RequerimientoRespaldo, factor: float = FACTOR_INVERSOR) -> float:
    """Potencia mínima recomendada del inversor o del generador (W)."""
    return max(req.potencia_continua_w * factor, req.pico_arranque_w)


def autonomia_horas(capacidad_wh: float, potencia_media_w: float, quimica: str = "Litio (LiFePO4)",
                    eficiencia_inversor: float = EFICIENCIA_INVERSOR) -> float:
    """Cuántas horas dura una batería con una carga promedio dada."""
    if potencia_media_w <= 0:
        return float("inf")
    util = capacidad_wh * PROFUNDIDAD_DESCARGA.get(quimica, 0.8) * eficiencia_inversor
    return util / potencia_media_w


def consumo_generador_lph(potencia_nominal_w: float, carga_w: float) -> float:
    """Litros de gasolina por hora de un generador con cierta carga."""
    if potencia_nominal_w <= 0:
        raise ValueError("La potencia del generador debe ser positiva.")
    fraccion = min(1.0, max(_GEN_CARGA_MIN, carga_w / potencia_nominal_w))
    return (potencia_nominal_w / _GEN_REF_W) * (_GEN_A + _GEN_B * fraccion)


def costo_combustible(potencia_nominal_w: float, carga_w: float, horas: float,
                      precio_galon: float) -> tuple[float, float]:
    """Devuelve (litros, costo_usd) de usar un generador durante ``horas``."""
    litros = consumo_generador_lph(potencia_nominal_w, carga_w) * horas
    return litros, litros / LITROS_POR_GALON * precio_galon


def costo_recarga(energia_wh: float, precio_kwh: float, eficiencia_carga: float = EFICIENCIA_CARGA,
                  eficiencia_inversor: float = EFICIENCIA_INVERSOR) -> float:
    """Costo de volver a cargar la batería con la red eléctrica (USD)."""
    kwh_red = energia_wh / 1000 / (eficiencia_carga * eficiencia_inversor)
    return kwh_red * precio_kwh


def evaluar_equipos(equipos: list[dict], req: RequerimientoRespaldo, quimica: str,
                    precio_galon: float, precio_kwh: float) -> list[dict]:
    """Evalúa cada equipo del catálogo frente al requerimiento del hogar.

    Devuelve una lista de diccionarios con: si cumple, autonomía, costo
    inicial, costo por corte y una explicación corta.
    """
    pot_req = potencia_inversor_w(req)
    resultados = []
    for eq in equipos:
        precio = (float(eq["precio_min_usd"]) + float(eq["precio_max_usd"])) / 2
        pot = float(eq["potencia_w"])
        cumple_pot = pot >= pot_req
        if eq["tipo"] == "Batería":
            cap = float(eq["capacidad_wh"])
            horas = autonomia_horas(cap, req.potencia_media_w, quimica)
            cumple_ene = horas >= req.horas_corte
            costo_corte = costo_recarga(req.energia_wh, precio_kwh)
            litros = 0.0
        else:  # Generador
            horas = float("inf")
            cumple_ene = True
            litros, costo_corte = costo_combustible(pot, req.potencia_media_w, req.horas_corte, precio_galon)
        cumple = cumple_pot and cumple_ene
        if cumple:
            motivo = "Cubre la potencia y todo el corte."
        elif not cumple_pot:
            motivo = f"Le faltan {pot_req - pot:,.0f} W de potencia."
        else:
            motivo = f"Solo dura {horas:,.1f} h de {req.horas_corte:g} h."
        resultados.append({
            "id": eq["id"],
            "equipo": eq["nombre"],
            "tipo": eq["tipo"],
            "potencia_w": pot,
            "cumple": cumple,
            "autonomia_h": horas,
            "precio_usd": precio,
            "costo_por_corte_usd": costo_corte,
            "litros_por_corte": litros,
            "ruido": eq.get("ruido", ""),
            "capacidad_estimada": str(eq.get("capacidad_estimada", "no")) == "si",
            "motivo": motivo,
        })
    return resultados


def costo_acumulado(precio_inicial: float, costo_por_corte: float, n_cortes: int) -> list[float]:
    """Costo total después de 0, 1, ..., n cortes."""
    return [precio_inicial + costo_por_corte * k for k in range(n_cortes + 1)]
