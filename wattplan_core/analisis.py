"""
Análisis de datos con pandas (Capítulos 7 y 8 del curso).

1. Reconstrucción día a día de los cortes de 2024 a partir de los
   anuncios oficiales (``datos/app/cortes_2024.csv``).
2. Análisis de la encuesta del equipo (CSV exportado de Google Forms).
"""

from __future__ import annotations

import pandas as pd

DIAS_SEMANA = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


# ---------------------------------------------------------------------------
# 1. Cortes 2024
# ---------------------------------------------------------------------------
def expandir_cortes_diarios(periodos: pd.DataFrame) -> pd.DataFrame:
    """Convierte cada periodo (inicio, fin, horas) en una fila por día.

    ``horas_estimadas`` es el punto medio entre las horas mínimas y
    máximas anunciadas para ese periodo.
    """
    filas = []
    for p in periodos.itertuples(index=False):
        for dia in pd.date_range(p.fecha_inicio, p.fecha_fin, freq="D"):
            filas.append({
                "fecha": dia,
                "horas_min": float(p.horas_min),
                "horas_max": float(p.horas_max),
                "horas_estimadas": (float(p.horas_min) + float(p.horas_max)) / 2,
                "descripcion": p.descripcion,
                "fuente_url": p.fuente_url,
            })
    diario = pd.DataFrame(filas).sort_values("fecha").reset_index(drop=True)
    diario["dia_semana"] = diario["fecha"].dt.dayofweek.map(dict(enumerate(DIAS_SEMANA)))
    diario["semana"] = diario["fecha"].dt.to_period("W-SUN").dt.start_time
    diario["mes"] = diario["fecha"].dt.month
    diario["acumulado_h"] = diario["horas_estimadas"].cumsum()
    return diario


def resumen_cortes(diario: pd.DataFrame, reportado_h: float | None = None) -> dict:
    """Estadística descriptiva del periodo de cortes."""
    h = diario["horas_estimadas"]
    resumen = {
        "dias": int(len(diario)),
        "total_h": float(h.sum()),
        "total_min_h": float(diario["horas_min"].sum()),
        "total_max_h": float(diario["horas_max"].sum()),
        "promedio_h": float(h.mean()),
        "mediana_h": float(h.median()),
        "desviacion_h": float(h.std()),
        "maximo_h": float(diario["horas_max"].max()),
        "dias_10h_o_mas": int((diario["horas_max"] >= 10).sum()),
        "dias_completos_equivalentes": float(h.sum() / 24),
    }
    if reportado_h:
        resumen["reportado_h"] = float(reportado_h)
        resumen["diferencia_pct"] = 100 * (resumen["total_h"] - reportado_h) / reportado_h
    return resumen


def cortes_por_semana(diario: pd.DataFrame) -> pd.DataFrame:
    return (diario.groupby("semana", as_index=False)
            .agg(horas=("horas_estimadas", "sum"), promedio_diario=("horas_estimadas", "mean"),
                 maximo=("horas_max", "max"), dias=("fecha", "count")))


def cortes_por_mes(diario: pd.DataFrame) -> pd.DataFrame:
    nombres = {9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"}
    tabla = (diario.groupby("mes", as_index=False)
             .agg(horas=("horas_estimadas", "sum"), promedio_diario=("horas_estimadas", "mean"),
                  maximo=("horas_max", "max"), dias=("fecha", "count")))
    tabla["mes_nombre"] = tabla["mes"].map(nombres)
    return tabla


def matriz_calendario(diario: pd.DataFrame) -> pd.DataFrame:
    """Tabla semana x día de la semana (para el mapa de calor)."""
    tabla = diario.pivot_table(index="dia_semana", columns="semana", values="horas_estimadas", aggfunc="sum")
    return tabla.reindex(DIAS_SEMANA)


def distribucion_horas(diario: pd.DataFrame) -> pd.DataFrame:
    """Cuántos días hubo con cada duración de corte."""
    bins = [0, 3, 6, 9, 12, 15]
    etiquetas = ["0-3 h", "3-6 h", "6-9 h", "9-12 h", "12-14 h"]
    cat = pd.cut(diario["horas_estimadas"], bins=bins, labels=etiquetas, right=False)
    return cat.value_counts().reindex(etiquetas).fillna(0).astype(int).rename_axis("rango").reset_index(name="dias")


# ---------------------------------------------------------------------------
# 2. Encuesta
# ---------------------------------------------------------------------------
COLUMNAS_ENCUESTA = {
    "provincia": "¿En qué provincia vives?",
    "personas_hogar": "¿Cuántas personas viven en tu hogar?",
    "horas_corte_max": "¿Cuántas horas duró el corte más largo que viviste en 2024?",
    "tiene_respaldo": "¿Tienes algún equipo de respaldo eléctrico?",
    "tipo_respaldo": "¿Qué equipo de respaldo tienes?",
    "aparato_prioritario": "¿Qué aparato fue el más difícil de dejar sin energía?",
    "perdidas_usd": "¿Cuánto dinero estimas que perdiste por los cortes (USD)?",
    "equipos_danados": "¿Se dañó algún aparato por los cortes o el regreso de la luz?",
    "presupuesto": "¿Cuánto estarías dispuesto a invertir en respaldo?",
    "utilidad_app": "Del 1 al 5, ¿qué tan útil te parecería una herramienta como WattPlan?",
}

OPCIONES_RESPALDO = ["Ninguno", "Power bank", "Mini UPS", "UPS", "Generador", "Batería e inversor", "Paneles solares"]
OPCIONES_APARATO = ["Refrigeradora", "Internet / router", "Iluminación", "Bomba de agua", "Ventilación",
                    "Computadora", "Celular"]
OPCIONES_PRESUPUESTO = ["Menos de USD 50", "USD 50 a 200", "USD 200 a 500", "USD 500 a 1000", "Más de USD 1000"]


def normalizar_encuesta(df: pd.DataFrame) -> pd.DataFrame:
    """Renombra columnas largas de Google Forms a nombres cortos.

    Busca cada pregunta por coincidencia (sin importar mayúsculas), así
    funciona aunque Forms agregue la columna "Marca temporal".
    """
    renombres = {}
    for corto, pregunta in COLUMNAS_ENCUESTA.items():
        for col in df.columns:
            texto = str(col).strip().lower()
            if texto == corto or texto == pregunta.lower() or pregunta.lower()[:40] in texto:
                renombres[col] = corto
                break
    salida = df.rename(columns=renombres).copy()
    for col in ["personas_hogar", "horas_corte_max", "perdidas_usd", "utilidad_app"]:
        if col in salida:
            salida[col] = pd.to_numeric(salida[col], errors="coerce")
    for col in ["tiene_respaldo", "equipos_danados"]:
        if col in salida:
            salida[col] = salida[col].astype(str).str.strip().str.capitalize().replace({"Si": "Sí"})
    return salida


def faltantes_encuesta(df: pd.DataFrame) -> list[str]:
    return [c for c in COLUMNAS_ENCUESTA if c not in df.columns]


def resumen_encuesta(df: pd.DataFrame) -> dict:
    res = {"respuestas": int(len(df))}
    if "tiene_respaldo" in df:
        res["pct_con_respaldo"] = float((df["tiene_respaldo"] == "Sí").mean() * 100)
    if "horas_corte_max" in df:
        res["mediana_horas_corte"] = float(df["horas_corte_max"].median())
    if "perdidas_usd" in df:
        res["perdida_promedio"] = float(df["perdidas_usd"].mean())
        res["perdida_total"] = float(df["perdidas_usd"].sum())
    if "equipos_danados" in df:
        res["pct_equipos_danados"] = float((df["equipos_danados"] == "Sí").mean() * 100)
    if "utilidad_app" in df:
        res["utilidad_promedio"] = float(df["utilidad_app"].mean())
    if "aparato_prioritario" in df and not df["aparato_prioritario"].dropna().empty:
        res["aparato_top"] = str(df["aparato_prioritario"].mode().iloc[0])
    return res


def conteo(df: pd.DataFrame, columna: str, orden: list[str] | None = None) -> pd.DataFrame:
    serie = df[columna].dropna().astype(str).value_counts()
    if orden:
        serie = serie.reindex([o for o in orden if o in serie.index] + [i for i in serie.index if i not in orden])
    return serie.rename_axis(columna).reset_index(name="respuestas")


def plantilla_encuesta() -> pd.DataFrame:
    return pd.DataFrame(columns=list(COLUMNAS_ENCUESTA.keys()))
