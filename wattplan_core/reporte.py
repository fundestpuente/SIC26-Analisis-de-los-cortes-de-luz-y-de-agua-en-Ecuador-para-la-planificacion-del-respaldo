"""Genera un reporte en Markdown con el plan del usuario (para descargar)."""

from __future__ import annotations

from datetime import datetime

from .calculos import RequerimientoRespaldo
from .modelos import Hogar


def generar_reporte(hogar: Hogar, costo_mensual: float, req: RequerimientoRespaldo | None,
                    bateria_wh: float | None, inversor_w: float | None, opciones: list[dict] | None,
                    quimica: str = "Litio (LiFePO4)") -> str:
    lineas = [
        "# Plan de energía WattPlan",
        f"_Generado el {datetime.now():%d/%m/%Y %H:%M}_",
        "",
        "## 1. Consumo del hogar",
        f"- Aparatos registrados: **{len(hogar)}**",
        f"- Consumo estimado: **{hogar.consumo_mensual_kwh():,.1f} kWh/mes**",
        f"- Costo estimado de energía: **USD {costo_mensual:,.2f}/mes** (energía + comercialización)",
        "",
        "| Aparato | Cant. | Prioridad | kWh/mes |",
        "|---|---:|---|---:|",
    ]
    for ap in hogar.ranking_consumo():
        lineas.append(f"| {ap.nombre} | {ap.cantidad} | {ap.prioridad} | {ap.energia_mes_kwh():,.1f} |")

    if req is not None:
        lineas += [
            "",
            f"## 2. Respaldo para un corte de {req.horas_corte:g} horas",
            f"- Energía necesaria: **{req.energia_wh:,.0f} Wh**",
            f"- Potencia continua: **{req.potencia_continua_w:,.0f} W** (pico de arranque {req.pico_arranque_w:,.0f} W)",
        ]
        if bateria_wh:
            lineas.append(f"- Batería recomendada ({quimica}): **{bateria_wh:,.0f} Wh**")
        if inversor_w:
            lineas.append(f"- Inversor o generador mínimo: **{inversor_w:,.0f} W**")
    if opciones:
        lineas += ["", "## 3. Equipos evaluados", "",
                   "| Equipo | ¿Cumple? | Precio ref. (USD) | Costo por corte (USD) | Comentario |",
                   "|---|---|---:|---:|---|"]
        for op in opciones:
            lineas.append(f"| {op['equipo']} | {'Sí' if op['cumple'] else 'No'} | {op['precio_usd']:,.0f} | "
                          f"{op['costo_por_corte_usd']:,.2f} | {op['motivo']} |")
    lineas += ["", "---",
               "Precios referenciales tomados de medios ecuatorianos (2024-2026); confirma con el proveedor.",
               "Los generadores deben usarse al aire libre, lejos de puertas y ventanas."]
    return "\n".join(lineas)
