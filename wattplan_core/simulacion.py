"""
Simulación minuto a minuto del estado de carga de la batería durante un corte.

Supuesto: cada aparato se enciende al inicio del corte y funciona las
horas indicadas; los que se usan todo el corte (refrigeradora, router)
quedan encendidos hasta el final.
"""

from __future__ import annotations

import pandas as pd

from .calculos import EFICIENCIA_INVERSOR, PROFUNDIDAD_DESCARGA
from .modelos import Aparato


def simular_bateria(aparatos_horas: list[tuple[Aparato, float]], horas_corte: float, capacidad_wh: float,
                    quimica: str = "Litio (LiFePO4)", hora_inicio: int = 18, paso_min: int = 10) -> pd.DataFrame:
    """Devuelve un DataFrame con la carga (W) y el % de batería en cada paso.

    El 0 % de la tabla corresponde al límite de descarga recomendado,
    no a la batería físicamente vacía.
    """
    if horas_corte <= 0:
        raise ValueError("La duración del corte debe ser positiva.")
    util_wh = capacidad_wh * PROFUNDIDAD_DESCARGA.get(quimica, 0.8) * EFICIENCIA_INVERSOR
    pasos = int(horas_corte * 60 // paso_min)
    restante = util_wh
    filas = []
    for k in range(pasos + 1):
        minuto = k * paso_min
        hora = minuto / 60
        carga = sum(ap.potencia_media_w for ap, h in aparatos_horas if hora < min(h, horas_corte))
        pct = max(0.0, 100 * restante / util_wh) if util_wh > 0 else 0.0
        reloj = (hora_inicio * 60 + minuto) % (24 * 60)
        filas.append({
            "minuto": minuto,
            "hora_corte": hora,
            "reloj": f"{reloj // 60:02d}:{reloj % 60:02d}",
            "carga_w": carga,
            "bateria_pct": pct,
            "agotada": restante <= 0,
        })
        restante -= carga * paso_min / 60
    return pd.DataFrame(filas)


def hora_de_agotamiento(sim: pd.DataFrame) -> float | None:
    """Primera hora del corte en la que la batería llega a 0 % (o None)."""
    agotada = sim[sim["agotada"]]
    return None if agotada.empty else float(agotada["hora_corte"].iloc[0])
