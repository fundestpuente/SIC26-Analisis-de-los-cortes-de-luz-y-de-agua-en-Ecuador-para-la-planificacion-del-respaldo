"""
Análisis exploratorio de los datos limpios y figuras (datos/limpios → resultados/).

Responde las preguntas de los dos objetivos del proyecto:

Objetivo 1 · Luz
  P1. ¿Cuántas horas al día se cortó la luz en 2024 y cómo evolucionó?
  P2. ¿A qué hora del día se desconectaba más carga?
  P3. ¿Qué distribuidoras concentran los cortes y las pérdidas de energía?
  P4. ¿Cuánto consume cada aparato y cuánto dura cada equipo de respaldo?
Objetivo 2 · Agua
  P5. ¿Qué provincias y cantones tienen menos acceso al agua por red pública?
  P6. ¿Dónde hubo racionamiento de agua en 2024 y de cuánto?
  P7. ¿Cuántas horas al día falta el agua en cada región?

Uso:  python -m analisis.exploracion
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from wattplan_core.algoritmos import mochila_01, seleccion_voraz  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
LIMPIOS = RAIZ / "datos" / "limpios"
RESULTADOS = RAIZ / "resultados"
FIGURAS = RESULTADOS / "figuras"

# Paleta: azul Samsung para lo principal, ámbar para luz, cian para agua, grises para el contexto.
AZUL, AMBAR, CIAN, GRIS, TINTA = "#1428A0", "#D97706", "#0891B2", "#9CA3AF", "#1F2937"
NIVELES = {"Crítico (<50 %)": "#B91C1C", "Bajo (50-75 %)": "#F59E0B", "Medio (75-90 %)": "#60A5FA", "Alto (≥90 %)": AZUL}

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 200, "font.size": 10.5, "axes.titlesize": 13, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#D1D5DB", "axes.labelcolor": TINTA, "xtick.color": "#4B5563", "ytick.color": "#4B5563",
    "axes.grid": True, "grid.color": "#E5E7EB", "grid.linewidth": 0.8, "axes.axisbelow": True,
})


def leer(nombre: str, **kw) -> pd.DataFrame:
    return pd.read_csv(LIMPIOS / nombre, **kw)


def guardar(fig, nombre: str, fuente: str) -> str:
    fig.text(0.01, 0.01, f"Fuente: {fuente}", fontsize=8, color="#6B7280")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    ruta = FIGURAS / f"{nombre}.png"
    fig.savefig(ruta, facecolor="white")
    plt.close(fig)
    return ruta.name


# --------------------------------------------------------------------------- Objetivo 1 · Luz
def p1_horas_corte_2024(res: dict) -> str:
    ev = leer("eventos_luz.csv", parse_dates=["fecha"])
    res_2024 = ev[(ev["fecha"].dt.year == 2024) & (ev["segmento"] == "Residencial y comercial")].copy()
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.step(res_2024["fecha"], res_2024["horas_corte_dia"], where="post", color=AMBAR, lw=2.4)
    ax.fill_between(res_2024["fecha"], res_2024["horas_corte_dia"], step="post", color=AMBAR, alpha=0.15)
    pico = res_2024.loc[res_2024["horas_corte_dia"].idxmax()]
    ax.annotate(f"{pico['horas_corte_dia']:.0f} h/día\n{pico['fecha']:%d-%b}", (pico["fecha"], pico["horas_corte_dia"]),
                xytext=(-70, -6), textcoords="offset points", fontsize=10, fontweight="bold", color=TINTA,
                arrowprops=dict(arrowstyle="-", color=GRIS))
    ax.set_ylabel("Horas de corte por día")
    ax.set_title("P1 · Los cortes de luz de 2024 llegaron a 14 horas diarias")
    ax.set_ylim(0, 16)
    res["luz"]["max_horas_dia_2024"] = float(pico["horas_corte_dia"])
    res["luz"]["fecha_max_2024"] = pico["fecha"].strftime("%Y-%m-%d")
    return guardar(fig, "01_horas_corte_2024", "BCE, Apuntes de Economía No. 77 (2024)")


def p2_curva_horaria(res: dict) -> str:
    c = leer("cenace_curva_horaria_2024.csv")
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(c["hora"], c["carga_desconectada_mw"], color=AZUL, lw=2.6, marker="o", ms=4, label="Carga desconectada (real)")
    ax.plot(c["hora"], c["programada_pmse_mw"], color=GRIS, lw=1.6, ls="--", label="Programada por las distribuidoras")
    top = c.nlargest(3, "carga_desconectada_mw").sort_values("hora")
    ax.axvspan(top["hora"].min() - 0.5, top["hora"].max() + 0.5, color=AMBAR, alpha=0.12)
    ax.text(top["hora"].mean(), c["carga_desconectada_mw"].max() + 90, "Horas de más cortes", ha="center", color=AMBAR, fontweight="bold")
    ax.set_xticks(range(0, 24, 2), [f"{h:02d}h" for h in range(0, 24, 2)])
    ax.set_ylabel("MW desconectados")
    ax.set_ylim(0, c["carga_desconectada_mw"].max() + 260)
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("P2 · La luz se cortaba más por la tarde (un día de seguimiento, 2024)")
    tarde = c[c["hora"].between(13, 19)]["carga_desconectada_mw"].mean()
    madrugada = c[c["hora"].between(0, 6)]["carga_desconectada_mw"].mean()
    res["luz"]["horas_pico"] = [int(h) for h in top["hora"]]
    res["luz"]["mw_tarde_vs_madrugada"] = round(tarde / madrugada, 2)
    return guardar(fig, "02_curva_horaria_cortes", "CENACE, Rendición de Cuentas 2024 (Fig. 18, valores aproximados del gráfico)")


def p3_distribuidoras(res: dict) -> list[str]:
    hd = leer("cenace_horas_desconexion_2025.csv").sort_values("horas_desconexion")
    hd = hd[hd["horas_desconexion"] > 0]
    fig, ax = plt.subplots(figsize=(8.5, 5.4))
    colores = [AMBAR if v >= hd["horas_desconexion"].quantile(0.75) else GRIS for v in hd["horas_desconexion"]]
    ax.barh(hd["empresa"], hd["horas_desconexion"], color=colores, height=0.68)
    for y, v in enumerate(hd["horas_desconexion"]):
        ax.text(v + 6, y, f"{v:.0f} h", va="center", fontsize=9)
    ax.set_xlabel("Horas de desconexión de carga por mantenimientos (2025)")
    ax.set_title("P3a · La Costa concentró las desconexiones de 2025")
    ax.grid(axis="y", visible=False)
    f1 = guardar(fig, "03_horas_desconexion_2025", "CENACE, Rendición de Cuentas 2025 (Fig. 11)")
    res["luz"]["horas_desconexion_2025"] = float(hd["horas_desconexion"].sum())
    res["luz"]["top_desconexion_2025"] = hd.iloc[-1]["empresa"]
    res["luz"]["top_desconexion_2025_horas"] = float(hd.iloc[-1]["horas_desconexion"])

    b = leer("balance_distribuidoras_2025.csv")
    anual = b.groupby("empresa").agg(disponible_mwh=("disponible_mwh", "sum"), perdidas_mwh=("perdidas_mwh", "sum"),
                                      no_tecnicas_mwh=("perdidas_no_tecnicas_mwh", "sum"))
    anual["perdidas_pct"] = 100 * anual["perdidas_mwh"] / anual["disponible_mwh"]
    anual["no_tecnicas_pct"] = 100 * anual["no_tecnicas_mwh"] / anual["disponible_mwh"]
    anual = anual.sort_values("perdidas_pct")
    nac = 100 * anual["perdidas_mwh"].sum() / anual["disponible_mwh"].sum()
    fig, ax = plt.subplots(figsize=(8.5, 5.6))
    ax.barh(anual.index, anual["perdidas_pct"] - anual["no_tecnicas_pct"], color=GRIS, height=0.68, label="Técnicas")
    ax.barh(anual.index, anual["no_tecnicas_pct"], left=anual["perdidas_pct"] - anual["no_tecnicas_pct"], color=AMBAR, height=0.68, label="No técnicas (hurto, conexiones ilegales)")
    ax.axvline(nac, color=AZUL, lw=1.4, ls="--")
    ax.text(nac + 0.4, -1.1, f"Nacional {nac:.1f} %", color=AZUL, fontsize=9, fontweight="bold")
    ax.set_ylim(-1.6, len(anual) - 0.4)
    ax.set_xlabel("Pérdidas de energía en 2025 (% de la energía disponible)")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
    ax.grid(axis="y", visible=False)
    ax.set_title("P3b · En 5 distribuidoras se pierde 1 de cada 5 kWh o más")
    f2 = guardar(fig, "04_perdidas_distribuidoras_2025", "ARCONEL, Balance de energía 2025")
    res["luz"]["perdidas_nacional_pct"] = round(nac, 1)
    res["luz"]["perdidas_max"] = {"empresa": anual.index[-1], "pct": round(float(anual["perdidas_pct"].iloc[-1]), 1)}
    res["luz"]["perdidas_por_empresa"] = anual["perdidas_pct"].round(1).to_dict()

    dem = leer("cenace_demanda_mensual_2025.csv")
    mensual = dem.groupby("mes")["demanda_gwh"].sum()
    ie = leer("cenace_intercambios_2025.csv").set_index("mes")
    fig, ax = plt.subplots(figsize=(9, 4.2))
    meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    ax.bar(meses, ie["importacion_gwh"], color=AMBAR, label="Importación (GWh)")
    ax.bar(meses, -ie["exportacion_gwh"], color=GRIS, label="Exportación (GWh)")
    ax.axhline(0, color=TINTA, lw=0.8)
    ax.set_ylabel("GWh")
    ax.legend(frameon=False, loc="upper center", ncol=2)
    ax.set_title("P3c · Ecuador importó más luz en los meses secos (2025)")
    f3 = guardar(fig, "05_importaciones_2025", "CENACE, Rendición de Cuentas 2025 (Figs. 12 y 13)")
    res["luz"]["demanda_2025_gwh"] = round(float(mensual.sum()), 1)
    res["luz"]["importacion_2025_gwh"] = round(float(ie["importacion_gwh"].sum()), 1)
    return [f1, f2, f3]


def nombre_corto(nombre: str) -> str:
    """'Refrigeradora domestica eficiente (Clase A)' -> 'Refrigeradora doméstica eficiente'."""
    import re
    base = re.sub(r"\s*\(.*?\)", "", nombre).split(" / ")[0].strip()
    for a, b in [("domestica", "doméstica"), ("electrica", "eléctrica"), ("induccion", "inducción"), ("bano", "baño"),
                 ("medico", "médico"), ("automatica", "automática"), ("portatil", "portátil"), ("Wi-Fi", "wifi")]:
        base = base.replace(a, b)
    return base


KITS = {
    "Kit básico": ["Router Wi-Fi / ONT Fibra Optica", "Foco LED sala y cocina (3 unidades x 10W)", "Cargador de celular y linterna recargable (x2)"],
    "Kit teletrabajo": ["Router Wi-Fi / ONT Fibra Optica", "Foco LED sala y cocina (3 unidades x 10W)", "Cargador de celular y linterna recargable (x2)", "Laptop / Computador portatil"],
    "Kit con refrigeradora": ["Router Wi-Fi / ONT Fibra Optica", "Foco LED sala y cocina (3 unidades x 10W)", "Cargador de celular y linterna recargable (x2)", "Refrigeradora domestica eficiente (Clase A)"],
}


def p4_aparatos_y_respaldo(res: dict) -> list[str]:
    ap = leer("aparatos.csv").sort_values("consumo_mensual_kwh")
    fig, ax = plt.subplots(figsize=(8.8, 6))
    colores = [CIAN if a else GRIS for a in ap["apto_bateria"]]
    ax.barh(ap["aparato"].map(nombre_corto), ap["consumo_mensual_kwh"], color=colores, height=0.7)
    for y, (k, c) in enumerate(zip(ap["consumo_mensual_kwh"], ap["costo_mensual_usd"])):
        ax.text(k + 2, y, f"{k:.0f} kWh · ${c:.2f}", va="center", fontsize=8.5)
    ax.set_xlabel("Consumo mensual (kWh) y costo con tarifa ARCONEL")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, ap["consumo_mensual_kwh"].max() * 1.28)
    ax.scatter([], [], color=CIAN, marker="s", label="Se puede conectar a batería")
    ax.scatter([], [], color=GRIS, marker="s", label="Solo generador o diferible")
    ax.legend(frameon=False, loc="lower right")
    ax.set_title("P4a · El aire acondicionado y la refrigeradora dominan la factura")
    f1 = guardar(fig, "06_consumo_aparatos", "Elaboración propia con RTE INEN 035, PLANEE y pliego tarifario ARCONEL")

    eq = leer("equipos_respaldo.csv")
    pot = ap.set_index("aparato")["potencia_w"]
    filas = []
    for kit, lista in KITS.items():
        carga = float(pot[lista].sum())
        for _, e in eq[eq["tipo_equipo"] == "Batería"].iterrows():
            horas = e["energia_util_wh"] / carga if e["potencia_max_watts"] >= carga else np.nan
            filas.append({"kit": kit, "carga_w": carga, "equipo": e["id_equipo"], "horas": horas})
    auton = pd.DataFrame(filas)
    tabla = auton.pivot_table(index="equipo", columns="kit", values="horas", sort=False)[list(KITS)]
    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    datos = np.ma.masked_invalid(np.minimum(tabla.values, 48))
    im = ax.imshow(datos, cmap="Blues", aspect="auto", vmin=0, vmax=48)
    for i in range(tabla.shape[0]):
        for j in range(tabla.shape[1]):
            v = tabla.values[i, j]
            txt = "no soporta" if np.isnan(v) else (f"{v:.0f} h" if v < 100 else f"{v:.0f} h")
            ax.text(j, i, txt, ha="center", va="center", fontsize=9, color="white" if (not np.isnan(v) and v > 26) else TINTA)
    cargas = auton.groupby("kit")["carga_w"].first()
    ax.set_xticks(range(len(KITS)), [f"{k}\n({cargas[k]:.0f} W)" for k in KITS])
    ax.set_yticks(range(len(tabla)), tabla.index)
    ax.grid(False)
    ax.set_title("P4b · Cuántas horas dura cada batería según lo que conectes")
    f2 = guardar(fig, "07_autonomia_respaldo", "Elaboración propia; energía útil = capacidad x profundidad de descarga x eficiencia. Los generadores duran lo que dure el combustible")
    res["luz"]["autonomia"] = {k: {e: (None if np.isnan(v) else round(float(v), 1)) for e, v in tabla[k].items()} for k in KITS}
    res["luz"]["cargas_kit_w"] = cargas.to_dict()

    # Mochila con los datos del equipo: batería de 1024 Wh y un corte de 8 horas.
    cand = ap[ap["apto_bateria"]].reset_index(drop=True)
    pesos = (cand["potencia_w"] * np.minimum(cand["horas_dia"], 8)).tolist()
    valores = cand["utilidad_0_100"].tolist()
    capacidad = float(eq.loc[eq["id_equipo"] == "BAT-1024", "energia_util_wh"].iloc[0])
    v_dp, i_dp = mochila_01(pesos, valores, capacidad)
    v_gr, i_gr = seleccion_voraz(pesos, valores, capacidad)
    res["luz"]["mochila"] = {
        "capacidad_wh": capacidad, "horas_corte": 8,
        "programacion_dinamica": {"valor": v_dp, "aparatos": cand.loc[i_dp, "aparato"].tolist(), "wh": round(sum(pesos[i] for i in i_dp), 1)},
        "voraz": {"valor": v_gr, "aparatos": cand.loc[i_gr, "aparato"].tolist(), "wh": round(sum(pesos[i] for i in i_gr), 1)},
    }
    return [f1, f2]


# --------------------------------------------------------------------------- Objetivo 2 · Agua
def p5_acceso_agua(res: dict) -> list[str]:
    ct = leer("cantones_agua.csv")
    prov = ct.groupby("provincia").agg(hogares=("total_hogares", "sum"), con_red=("hogares_con_red", "sum"),
                                         cantones=("canton", "count"))
    prov["red_pct"] = 100 * prov["con_red"] / prov["hogares"]
    prov = prov.sort_values("red_pct")
    nac = 100 * ct["hogares_con_red"].sum() / ct["total_hogares"].sum()
    fig, ax = plt.subplots(figsize=(8.5, 6.4))
    colores = [NIVELES[n] for n in prov["red_pct"].map(lambda p: next(k for k, lim in [("Crítico (<50 %)", 50), ("Bajo (50-75 %)", 75), ("Medio (75-90 %)", 90), ("Alto (≥90 %)", 101)] if p < lim))]
    ax.barh(prov.index, prov["red_pct"], color=colores, height=0.7)
    for y, v in enumerate(prov["red_pct"]):
        ax.text(v + 0.8, y, f"{v:.0f} %", va="center", fontsize=8.5)
    ax.axvline(nac, color=TINTA, lw=1.2, ls="--")
    ax.text(nac - 1, len(prov) - 0.4, f"Nacional {nac:.1f} %", ha="right", fontsize=9, fontweight="bold")
    ax.set_xlim(0, 108)
    ax.set_xlabel("Hogares con agua por red pública (%)")
    ax.grid(axis="y", visible=False)
    ax.set_title("P5a · Acceso al agua por red pública, por provincia")
    f1 = guardar(fig, "08_acceso_agua_provincias", "INEC, Censo 2022 (ponderado por número de hogares)")

    peores = ct.nsmallest(15, "red_publica_pct").sort_values("red_publica_pct", ascending=False)
    fig, ax = plt.subplots(figsize=(8.5, 5.4))
    ax.barh(peores["canton"] + " (" + peores["provincia"] + ")", peores["red_publica_pct"], color="#B91C1C", height=0.7)
    for y, (v, h) in enumerate(zip(peores["red_publica_pct"], peores["hogares_sin_red"])):
        ax.text(v + 0.6, y, f"{v:.0f} % · {h:,.0f} hogares sin red".replace(",", "."), va="center", fontsize=8.5)
    ax.set_xlim(0, 60)
    ax.set_xlabel("Hogares con agua por red pública (%)")
    ax.grid(axis="y", visible=False)
    ax.set_title("P5b · Los 15 cantones con menos acceso al agua")
    f2 = guardar(fig, "09_cantones_menor_acceso", "INEC, Censo 2022")

    fig, ax = plt.subplots(figsize=(8.5, 4))
    ax.hist(ct["red_publica_pct"], bins=range(15, 105, 5), color=CIAN, edgecolor="white")
    media, mediana = ct["red_publica_pct"].mean(), ct["red_publica_pct"].median()
    ax.axvline(media, color=TINTA, ls="--", lw=1.2)
    ax.axvline(mediana, color=AMBAR, lw=1.6)
    ax.lines[0].set_label(f"Media {media:.1f} %")
    ax.lines[1].set_label(f"Mediana {mediana:.1f} %")
    ax.legend(frameon=False, loc="upper left")
    ax.set_xlabel("Hogares con agua por red pública (%)")
    ax.set_ylabel("Número de cantones")
    ax.set_title("P5c · Cómo se reparten los 221 cantones")
    f3 = guardar(fig, "10_distribucion_cantones", "INEC, Censo 2022")

    desc = ct["red_publica_pct"].describe()
    niveles = ct.groupby("nivel_acceso").agg(cantones=("canton", "count"), hogares_sin_red=("hogares_sin_red", "sum"))
    region = pd.crosstab(ct["region"], ct["nivel_acceso"])
    res["agua"].update({
        "cantones": int(len(ct)), "provincias": int(ct["provincia"].nunique()),
        "red_publica_nacional_pct": round(nac, 1), "hogares_sin_red": int(ct["hogares_sin_red"].sum()),
        "hogares_total": int(ct["total_hogares"].sum()),
        "estadisticas_cantones": {k: round(float(v), 2) for k, v in desc.items()},
        "cantones_por_nivel": niveles["cantones"].to_dict(),
        "hogares_sin_red_por_nivel": niveles["hogares_sin_red"].to_dict(),
        "niveles_por_region": region.to_dict(orient="index"),
        "provincia_menor": {"provincia": prov.index[0], "pct": round(float(prov["red_pct"].iloc[0]), 1)},
        "provincia_mayor": {"provincia": prov.index[-1], "pct": round(float(prov["red_pct"].iloc[-1]), 1)},
        "provincias": prov["red_pct"].round(1).to_dict(),
        "peores_cantones": peores.sort_values("red_publica_pct")[["canton", "provincia", "red_publica_pct", "hogares_sin_red"]].to_dict(orient="records"),
        "correlacion_hogares_acceso": round(float(np.corrcoef(np.log10(ct["total_hogares"]), ct["red_publica_pct"])[0, 1]), 2),
    })
    return [f1, f2, f3]


def p6_racionamiento(res: dict) -> list[str]:
    rc = leer("racionamiento_agua_cantones_2024.csv").sort_values("horas_sin_servicio_mes")
    fig, ax = plt.subplots(figsize=(8.5, 6.6))
    ax.barh(rc["canton"] + " (" + rc["provincia"] + ")", rc["horas_sin_servicio_mes"], color=CIAN, height=0.7)
    ax.axvline(360, color=TINTA, lw=1, ls=":")
    ax.text(352, len(rc) - 0.2, "medio mes sin agua", fontsize=8.5, ha="right")
    ax.set_ylim(-0.7, len(rc) + 0.4)
    for y, v in enumerate(rc["pct_tiempo_con_servicio"]):
        ax.text(rc["horas_sin_servicio_mes"].iloc[y] + 6, y, f"{v:.0f} % del tiempo con agua", va="center", fontsize=8)
    ax.set_xlim(0, 920)
    ax.set_xlabel("Horas sin agua al mes (de 720)")
    ax.grid(axis="y", visible=False)
    ax.set_title("P6 · Cantones con racionamiento de agua en 2024")
    f1 = guardar(fig, "11_racionamiento_agua_2024", "INEC, datos abiertos APA GADM 2024")

    reg = leer("continuidad_agua_regiones_2024.csv")
    fig, ax = plt.subplots(figsize=(8.5, 3.2))
    ax.barh(reg["region"], reg["horas_con_agua_dia"], color=CIAN, height=0.6, label="Con agua")
    ax.barh(reg["region"], reg["horas_sin_agua_dia"], left=reg["horas_con_agua_dia"], color="#FCA5A5", height=0.6, label="Sin agua")
    for y, v in enumerate(reg["horas_sin_agua_dia"]):
        ax.text(24.3, y, f"{v:.1f} h sin agua", va="center", fontsize=9)
    ax.set_xlim(0, 29)
    ax.set_xticks(range(0, 25, 4))
    ax.set_xlabel("Horas del día (zonas urbanas, 2024)")
    ax.legend(frameon=False, loc="lower right", ncol=2, bbox_to_anchor=(1, 1.0))
    ax.grid(axis="y", visible=False)
    ax.set_title("P7 · Horas al día con y sin agua en la red pública")
    f2 = guardar(fig, "12_continuidad_regiones", "INEC-ARCA-AME-BDE, Estadística de Agua Potable 2024")
    res["agua"]["racionamiento"] = {
        "cantones": int(len(rc)), "poblacion": int(rc["poblacion"].sum()),
        "peor": rc.iloc[-1][["canton", "provincia", "horas_sin_servicio_mes", "pct_tiempo_con_servicio"]].to_dict(),
        "mediana_horas_sin_servicio": float(rc["horas_sin_servicio_mes"].median()),
    }
    res["agua"]["continuidad_regiones"] = reg.set_index("region")["horas_sin_agua_dia"].to_dict()
    return [f1, f2]


# --------------------------------------------------------------------------- todo junto
def ejecutar() -> dict:
    FIGURAS.mkdir(parents=True, exist_ok=True)
    res: dict = {"luz": {}, "agua": {}, "figuras": []}
    res["figuras"].append(p1_horas_corte_2024(res))
    res["figuras"].append(p2_curva_horaria(res))
    res["figuras"] += p3_distribuidoras(res)
    res["figuras"] += p4_aparatos_y_respaldo(res)
    res["figuras"] += p5_acceso_agua(res)
    res["figuras"] += p6_racionamiento(res)
    rep = leer("reporte_limpieza.csv")
    res["datos"] = {"tablas_limpias": int(len(rep)), "filas_crudas": int(rep.drop_duplicates("archivo_crudo")["filas_entrada"].sum()),
                    "filas_limpias": int(rep["filas_salida"].sum())}
    (RESULTADOS / "resumen.json").write_text(json.dumps(res, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    return res


if __name__ == "__main__":
    r = ejecutar()
    print(f"{len(r['figuras'])} figuras en {FIGURAS}")
    print(json.dumps({k: v for k, v in r["luz"].items() if k in ("max_horas_dia_2024", "horas_pico", "perdidas_nacional_pct")}, ensure_ascii=False))
