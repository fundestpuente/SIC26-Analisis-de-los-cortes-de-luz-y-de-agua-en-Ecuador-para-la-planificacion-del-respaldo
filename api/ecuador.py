"""
Servicios de la sección «Ecuador en datos».

Lee las tablas que deja la limpieza (datos/limpios) y el resumen del análisis
(resultados/resumen.json) y los entrega como JSON para la página web.
Si las tablas limpias no existen, ejecuta primero la limpieza.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import pandas as pd

from analisis import exploracion, limpieza
from api.servicios import limpiar, registros

RAIZ = Path(__file__).resolve().parent.parent
LIMPIOS = RAIZ / "datos" / "limpios"
RESUMEN = RAIZ / "resultados" / "resumen.json"


def _asegurar() -> None:
    if not (LIMPIOS / "reporte_limpieza.csv").exists():
        limpieza.ejecutar()
    if not RESUMEN.exists():
        exploracion.ejecutar()


@lru_cache(maxsize=None)
def _tabla(nombre: str) -> pd.DataFrame:
    _asegurar()
    return pd.read_csv(LIMPIOS / nombre)


@lru_cache(maxsize=1)
def _resumen() -> dict:
    _asegurar()
    return json.loads(RESUMEN.read_text(encoding="utf-8"))


def datos_ecuador() -> dict:
    r = _resumen()
    ct = _tabla("cantones_agua.csv")
    prov = (ct.groupby(["provincia", "region"], as_index=False)
              .agg(hogares=("total_hogares", "sum"), con_red=("hogares_con_red", "sum"), cantones=("canton", "count"),
                   criticos=("nivel_acceso", lambda s: int((s == "Crítico (<50 %)").sum()))))
    prov["red_pct"] = (100 * prov["con_red"] / prov["hogares"]).round(1)
    prov = prov.sort_values("red_pct")

    curva = _tabla("cenace_curva_horaria_2024.csv")
    racion = _tabla("racionamiento_agua_cantones_2024.csv")
    descon = _tabla("cenace_horas_desconexion_2025.csv")
    perdidas = r["luz"]["perdidas_por_empresa"]
    reporte = _tabla("reporte_limpieza.csv")
    regiones = _tabla("continuidad_agua_regiones_2024.csv")
    eventos = _tabla("eventos_luz.csv")
    eventos = eventos[eventos["segmento"] == "Residencial y comercial"]

    return limpiar({
        "kpis": {
            "cantones": r["agua"]["cantones"], "red_publica_pct": r["agua"]["red_publica_nacional_pct"],
            "hogares_sin_red": r["agua"]["hogares_sin_red"],
            "cantones_criticos": r["agua"]["cantones_por_nivel"].get("Crítico (<50 %)", 0),
            "max_horas_dia_2024": r["luz"]["max_horas_dia_2024"], "perdidas_pct": r["luz"]["perdidas_nacional_pct"],
            "horas_desconexion_2025": r["luz"]["horas_desconexion_2025"],
        },
        "provincias": registros(prov),
        "curva_horaria": registros(curva),
        "horas_pico": r["luz"]["horas_pico"],
        "eventos_2024": registros(eventos[eventos["fecha"].str.startswith("2024")][["fecha", "horas_corte_dia", "descripcion", "fuente"]]),
        "racionamiento": registros(racion.sort_values("horas_sin_servicio_mes", ascending=False)),
        "regiones": registros(regiones),
        "desconexion_2025": registros(descon.sort_values("horas_desconexion", ascending=False)),
        "perdidas_2025": [{"empresa": k, "pct": v} for k, v in sorted(perdidas.items(), key=lambda x: -x[1])],
        "mochila": {**r["luz"]["mochila"], **{k: {**r["luz"]["mochila"][k], "aparatos": [exploracion.nombre_corto(a) for a in r["luz"]["mochila"][k]["aparatos"]]}
                                               for k in ("programacion_dinamica", "voraz")}},
        "autonomia": r["luz"]["autonomia"], "cargas_kit_w": r["luz"]["cargas_kit_w"],
        "estadisticas_cantones": r["agua"]["estadisticas_cantones"],
        "flujo": {**r["datos"], "archivos_crudos": len([p for p in (RAIZ / "datos" / "crudos").rglob("*") if p.suffix in {".csv", ".xlsx"}]),
                  "figuras": len(r["figuras"])},
        "reporte": registros(reporte),
        "lista_cantones": registros(ct[["provincia", "canton"]].sort_values(["provincia", "canton"])),
    })


def canton(provincia: str, nombre: str) -> dict:
    ct = _tabla("cantones_agua.csv")
    fila = ct[(ct["provincia"] == provincia) & (ct["canton"] == nombre)]
    if fila.empty:
        raise KeyError(f"No existe el cantón {nombre} en {provincia}")
    c = fila.iloc[0].to_dict()
    prov = ct[ct["provincia"] == provincia]
    c["puesto_provincia"] = int((prov["red_publica_pct"] > c["red_publica_pct"]).sum() + 1)
    c["cantones_provincia"] = int(len(prov))
    c["puesto_nacional"] = int((ct["red_publica_pct"] > c["red_publica_pct"]).sum() + 1)
    c["percentil"] = round(float(100 * (ct["red_publica_pct"] < c["red_publica_pct"]).mean()), 0)

    rc = _tabla("racionamiento_agua_cantones_2024.csv")
    rac = rc[(rc["provincia"] == provincia) & (rc["canton"] == nombre)]
    c["racionamiento_2024"] = registros(rac)[0] if len(rac) else None

    reg = _tabla("continuidad_agua_regiones_2024.csv").set_index("region")
    region = "Galápagos" if c["region"] == "Insular" else c["region"]
    c["horas_sin_agua_region"] = float(reg.loc[region, "horas_sin_agua_dia"]) if region in reg.index else None

    descon = _tabla("cenace_horas_desconexion_2025.csv").set_index("empresa")["horas_desconexion"]
    c["horas_desconexion_empresa_2025"] = float(descon.get(c["empresa"], 0)) if c.get("empresa") else None
    perd = _resumen()["luz"]["perdidas_por_empresa"]
    c["perdidas_empresa_pct"] = perd.get(c.get("empresa"))

    # Días de reserva sugeridos: más días donde hay menos red o hubo racionamiento.
    dias = 2
    if c["red_publica_pct"] < 75 or c["riesgo_apagon_equipo"] == "Alto":
        dias = 3
    if c["red_publica_pct"] < 50 or (c["racionamiento_2024"] and c["racionamiento_2024"]["horas_sin_servicio_mes"] >= 360):
        dias = 5
    c["dias_reserva_sugeridos"] = dias
    return limpiar(c)
