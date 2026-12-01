"""
Limpieza de los datos que recolectó el equipo (datos/crudos → datos/limpios).

Cada función recibe un archivo crudo, lo deja en formato estándar y anota en
el reporte qué se corrigió. Reglas que siguen todas las tablas limpias:

- Columnas en minúsculas_con_guion_bajo y unidades en el nombre (_mwh, _pct, _horas).
- Fechas en formato AAAA-MM-DD.
- Números como números (no texto) y decimales con punto.
- Sin filas de "TOTAL" ni filas vacías: los totales se calculan, no se copian.
- Cada fila conserva su fuente y se marca si la cifra es oficial o una
  estimación del equipo.

Uso:  python -m analisis.limpieza
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
CRUDOS = RAIZ / "datos" / "crudos"
LIMPIOS = RAIZ / "datos" / "limpios"

MESES = {"ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6,
         "jul": 7, "ago": 8, "sep": 9, "oct": 10, "nov": 11, "dic": 12}


# --------------------------------------------------------------------------- reporte
@dataclass
class Reporte:
    """Bitácora de la limpieza: una fila por tabla con lo que se hizo."""

    filas: list[dict] = field(default_factory=list)

    def anotar(self, tabla: str, origen: str, entrada: int, salida: int, acciones: list[str]) -> None:
        self.filas.append({
            "tabla_limpia": tabla, "archivo_crudo": origen,
            "filas_entrada": entrada, "filas_salida": salida,
            "acciones": " | ".join(acciones),
        })

    def a_dataframe(self) -> pd.DataFrame:
        return pd.DataFrame(self.filas)


# --------------------------------------------------------------------------- utilidades
def snake(texto: str) -> str:
    """'Energía Recibida MEM MWh' -> 'energia_recibida_mem_mwh'."""
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    t = re.sub(r"[^0-9a-zA-Z]+", "_", t).strip("_").lower()
    return re.sub(r"_+", "_", t)


def sin_tildes(texto: str) -> str:
    return unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()


# Un solo nombre para cada empresa eléctrica, venga de ARCONEL o de CENACE.
EMPRESAS = {
    "ambato": "E.E. Ambato", "azogues": "E.E. Azogues", "bolivar": "CNEL Bolívar",
    "guayaquil": "CNEL Guayaquil", "centro sur": "E.E. Centro Sur", "centrosur": "E.E. Centro Sur",
    "cotopaxi": "E.E. Cotopaxi", "elepco": "E.E. Cotopaxi", "el oro": "CNEL El Oro",
    "esmeraldas": "CNEL Esmeraldas", "galapagos": "E.E. Galápagos",
    "guayas los rios": "CNEL Guayas Los Ríos", "los rios": "CNEL Los Ríos", "manabi": "CNEL Manabí",
    "milagro": "CNEL Milagro", "norte": "E.E. Norte", "emelnorte": "E.E. Norte",
    "quito": "E.E. Quito", "riobamba": "E.E. Riobamba", "santa elena": "CNEL Santa Elena",
    "sta elena": "CNEL Santa Elena", "santo domingo": "CNEL Santo Domingo",
    "sto domingo": "CNEL Santo Domingo", "sucumbios": "CNEL Sucumbíos", "sur": "E.E. Regional Sur",
    "regional sur": "E.E. Regional Sur", "regional norte": "E.E. Norte",
}


def normalizar_empresa(nombre: str) -> str | None:
    """'CNEL EP - STO DOMINGO', 'CNEL-Sto. Domingo' y 'CNEL EP SANTO DOMINGO' -> 'CNEL Santo Domingo'."""
    t = sin_tildes(nombre).lower()
    t = re.sub(r"\b(cnel|ep|e\.e\.|ee\.|e e|empresa electrica)\b", " ", t)
    t = re.sub(r"[^a-z ]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    # el nombre más largo primero: "guayas los rios" antes que "los rios"
    for clave in sorted(EMPRESAS, key=len, reverse=True):
        if re.search(rf"\b{clave}\b", t):
            return EMPRESAS[clave]
    return None


def tipo_fuente(fuente: str) -> str:
    """Clasifica la fuente: oficial, prensa o estimación del equipo."""
    f = sin_tildes(str(fuente)).lower()
    if "propuesta" in f:
        return "estimacion_equipo"
    if any(k in f for k in ["cenace", "bce", "inec", "sngr", "arconel", "oms", "ops", "onu", "mem", "rte", "plan"]):
        if any(k in f for k in ["extra", "oriente", "ecuavisa", "primicias"]):
            return "prensa_y_oficial"
        return "oficial"
    return "prensa"


def tabla_excel(ruta: Path, hoja: str, encabezado: str) -> pd.DataFrame:
    """Lee una hoja con títulos arriba: busca la fila cuyo primer valor es `encabezado`."""
    bruto = pd.read_excel(ruta, sheet_name=hoja, header=None)
    fila = bruto.index[bruto[0].astype(str).str.strip() == encabezado][0]
    df = bruto.iloc[fila + 1:].copy()
    df.columns = [snake(c) if pd.notna(c) else f"col_{i}" for i, c in enumerate(bruto.iloc[fila])]
    return df.dropna(how="all")


def fecha_es(texto: str) -> pd.Timestamp | pd.NaT:
    """'19-sep-24' o '19-sep-2024 / 21-oct-2024' -> primera fecha."""
    m = re.search(r"(\d{1,2})-([a-z]{3})-(\d{2,4})", sin_tildes(str(texto)).lower())
    if not m:
        return pd.NaT
    d, mes, a = m.groups()
    a = int(a) + (2000 if len(a) == 2 else 0)
    return pd.Timestamp(year=a, month=MESES[mes], day=int(d))


# --------------------------------------------------------------------------- 1. ARCONEL
def limpiar_balance(rep: Reporte) -> pd.DataFrame:
    """Balance de energía mensual 2025 de las 20 distribuidoras (ARCONEL)."""
    crudo = pd.read_csv(CRUDOS / "balance_energia_2025.csv")
    df = crudo.copy()
    acciones = []

    columnas = {
        "Empresa": "empresa_original", "Grupo Empresa": "grupo", "Año": "anio", "Id Mes": "mes",
        "Energía Recibida MEM MWh": "recibida_mem_mwh",
        "Recibida Extra Alta Tension (MWh)": "recibida_extra_alta_tension_mwh",
        "Disponible Sistema MWh": "disponible_mwh",
        "Facturada Clientes Regulados MWh": "facturada_regulados_mwh",
        "Facturada Clientes No Regulados MWh": "facturada_no_regulados_mwh",
        "Pérdidas Sistema MWh": "perdidas_mwh",
        "Perdidas Técnicas Sistema Real MWh": "perdidas_tecnicas_mwh",
        "Perdidas No Técnicas Sistema Real MWh": "perdidas_no_tecnicas_mwh",
        "Pérdidas Sistema Año Móvil (%)": "perdidas_anio_movil_pct",
        "Pérdidas No Técnicas Sistema Año Móvil (%)": "perdidas_no_tecnicas_anio_movil_pct",
        "Potencia Sistema MW": "demanda_max_mw",
        "Fecha dem Max": "fecha_demanda_max",
        "Observaciones": "observaciones",
    }
    df = df[list(columnas)].rename(columns=columnas)
    acciones.append(f"se conservaron {len(columnas)} de {crudo.shape[1]} columnas y se renombraron a snake_case")

    df["observaciones"] = df["observaciones"].fillna("").str.replace(r"\s+", " ", regex=True).str.strip()
    acciones.append("observaciones con saltos de línea unidas en una sola línea")

    numericas = [c for c in df.columns if c.endswith(("_mwh", "_pct", "_mw"))]
    df[numericas] = df[numericas].apply(pd.to_numeric, errors="coerce")

    df["empresa"] = df["empresa_original"].map(normalizar_empresa)
    assert df["empresa"].notna().all(), "Hay una empresa sin nombre estándar"
    acciones.append(f"{df['empresa'].nunique()} empresas con nombre estándar (igual que en CENACE)")

    df["fecha_demanda_max"] = pd.to_datetime(df["fecha_demanda_max"], dayfirst=True, errors="coerce")
    fuera = df["fecha_demanda_max"].dt.year != df["anio"]
    df["fecha_inconsistente"] = fuera
    df.loc[fuera, "fecha_demanda_max"] = pd.NaT
    acciones.append(f"{int(fuera.sum())} fechas de demanda máxima con un año distinto al del registro: se marcaron y vaciaron")

    df["fecha"] = pd.to_datetime(dict(year=df["anio"], month=df["mes"], day=1))
    df["perdidas_mes_pct"] = (100 * df["perdidas_mwh"] / df["disponible_mwh"]).round(2)
    df["facturada_mwh"] = df[["facturada_regulados_mwh", "facturada_no_regulados_mwh"]].sum(axis=1)

    duplicados = df.duplicated(["empresa", "anio", "mes"]).sum()
    acciones.append(f"duplicados empresa-mes: {duplicados}")
    acciones.append("se calculó perdidas_mes_pct = pérdidas / energía disponible")

    df = df.drop(columns=["empresa_original"]).sort_values(["empresa", "mes"])
    orden = ["fecha", "anio", "mes", "empresa", "grupo"] + [c for c in df.columns if c not in {"fecha", "anio", "mes", "empresa", "grupo"}]
    df = df[orden]
    df["fuente"] = "ARCONEL - Balance de energía de distribuidoras 2025"
    df.to_csv(LIMPIOS / "balance_distribuidoras_2025.csv", index=False)
    rep.anotar("balance_distribuidoras_2025.csv", "balance_energia_2025.csv", len(crudo), len(df), acciones)
    return df


# --------------------------------------------------------------------------- 2. Cortes (luz y agua)
PATRON_RACION = re.compile(
    r"([\d.]+) h/día con servicio durante ([\d.]+) días/mes \(consumo promedio: ([\d.]+) m3/mes\)")


def limpiar_cortes(rep: Reporte) -> dict[str, pd.DataFrame]:
    """Separa el archivo de referencia en cuatro tablas, una por tipo de dato."""
    crudo = pd.read_csv(CRUDOS / "cortes_referencia.csv")
    df = crudo.copy()
    df["tipo_fuente"] = df["fuente"].map(tipo_fuente)
    df["fuente"] = df["fuente"].str.replace(r"Propuesta \w+", "Estimación propia", regex=True)
    salida = {}

    # 2a. Eventos de cortes de luz
    luz = df[(df["categoria"] == "evento_corte") & (df["tipo_corte"] == "luz")].copy()
    luz["fecha"] = pd.to_datetime(luz["fecha"])
    luz["segmento"] = np.where(luz["descripcion_evento"].str.contains("industrial", case=False), "Industrial (alto voltaje)", "Residencial y comercial")
    luz["poblacion_canton"] = np.where(luz["fecha"].dt.year == 2026, luz["poblacion_afectada"], np.nan)
    luz = luz.rename(columns={"duracion_horas_dia": "horas_corte_dia", "ciudad_o_zona": "zona",
                              "descripcion_evento": "descripcion", "franja_horaria_ref": "franja_horaria"})
    luz["verificado"] = luz["tipo_fuente"].eq("oficial")
    luz = luz[["fecha", "provincia", "canton", "zona", "segmento", "horas_corte_dia", "franja_horaria",
               "poblacion_canton", "descripcion", "fuente", "tipo_fuente", "verificado"]].sort_values("fecha")
    luz.to_csv(LIMPIOS / "eventos_luz.csv", index=False)
    salida["eventos_luz"] = luz
    rep.anotar("eventos_luz.csv", "cortes_referencia.csv", len(crudo), len(luz), [
        "solo filas evento_corte de luz",
        "se quitó duracion_referencia_horas (repetía 691 h del periodo en cada fila)",
        "en 2026 'poblacion_afectada' era la población del cantón: se renombró a poblacion_canton",
        "segmento industrial separado del residencial (24 h/día solo para alto voltaje)",
        f"{int((luz['tipo_fuente'] == 'estimacion_equipo').sum())} filas marcadas como estimación del equipo",
        f"{int((~luz['verificado']).sum())} filas de 2026 basadas en prensa quedan como 'por verificar' (verificado = False)",
    ])

    # 2b. Eventos de cortes de agua
    agua = df[(df["categoria"] == "evento_corte") & (df["tipo_corte"] == "agua")].copy()
    agua["fecha"] = pd.to_datetime(agua["fecha"])
    agua["afectacion_por_bombeo"] = agua["afectacion_por_bombeo"].astype(str).str.lower().eq("true")
    agua = agua.rename(columns={"duracion_horas_dia": "horas_corte_dia", "ciudad_o_zona": "zona",
                                "poblacion_afectada": "personas_afectadas", "descripcion_evento": "descripcion"})
    agua = agua[["fecha", "provincia", "canton", "zona", "horas_corte_dia", "personas_afectadas",
                 "afectacion_por_bombeo", "descripcion", "fuente", "tipo_fuente"]].sort_values("fecha")
    agua.to_csv(LIMPIOS / "eventos_agua.csv", index=False)
    salida["eventos_agua"] = agua
    rep.anotar("eventos_agua.csv", "cortes_referencia.csv", len(crudo), len(agua), [
        "solo filas evento_corte de agua", "afectacion_por_bombeo convertido a booleano",
        "Guayaquil (405.000 personas) proviene de una estimación del equipo: marcada así"])

    # 2c. Racionamiento de agua por cantón (INEC, datos abiertos APA GADM 2024)
    rc = df[df["categoria"] == "racionamiento_cantonal_2024"].copy()
    extraido = rc["descripcion_evento"].str.extract(PATRON_RACION).astype(float)
    extraido.columns = ["horas_servicio_dia", "dias_racionamiento_mes", "consumo_m3_mes"]
    rc = pd.concat([rc, extraido], axis=1)
    rc["horas_sin_servicio_mes"] = 30 * 24 - rc["horas_servicio_dia"] * rc["dias_racionamiento_mes"]
    coincide = np.isclose(rc["horas_sin_servicio_mes"], rc["duracion_referencia_horas"], atol=1)
    rc["pct_tiempo_con_servicio"] = (100 * (1 - rc["horas_sin_servicio_mes"] / 720)).round(1)
    rc = rc.rename(columns={"poblacion_afectada": "poblacion"})
    rc = rc[["provincia", "canton", "horas_servicio_dia", "dias_racionamiento_mes", "horas_sin_servicio_mes",
             "pct_tiempo_con_servicio", "consumo_m3_mes", "poblacion", "fuente"]].sort_values("horas_sin_servicio_mes", ascending=False)
    rc.to_csv(LIMPIOS / "racionamiento_agua_cantones_2024.csv", index=False)
    salida["racionamiento_agua"] = rc
    rep.anotar("racionamiento_agua_cantones_2024.csv", "cortes_referencia.csv", len(crudo), len(rc), [
        "horas de servicio, días y consumo extraídos del texto con una expresión regular",
        f"horas sin servicio al mes recalculadas (720 - horas x días): {int(coincide.sum())}/{len(rc)} coinciden con el archivo",
    ])

    # 2d. Continuidad regional del agua (INEC-ARCA-AME-BDE 2024)
    reg = df[df["categoria"] == "continuidad_regional_2024"].copy()
    reg["region"] = reg["canton"].str.replace("Regional - ", "", regex=False).replace({"Insular": "Galápagos"})
    reg["horas_sin_agua_dia"] = reg["duracion_horas_dia"]
    reg["horas_con_agua_dia"] = 24 - reg["horas_sin_agua_dia"]
    reg = reg[["region", "horas_con_agua_dia", "horas_sin_agua_dia", "fuente"]]
    reg.to_csv(LIMPIOS / "continuidad_agua_regiones_2024.csv", index=False)
    salida["continuidad"] = reg
    rep.anotar("continuidad_agua_regiones_2024.csv", "cortes_referencia.csv", len(crudo), len(reg), [
        "región normalizada", "horas con agua = 24 - horas sin agua"])
    return salida


# --------------------------------------------------------------------------- 3. Tarifas
def limpiar_tarifas(rep: Reporte) -> pd.DataFrame:
    crudo = pd.read_csv(CRUDOS / "tarifas_arconel.csv")
    df = crudo.rename(columns={"tarifa_usd_kwh": "precio_usd_kwh"}).copy()
    df["kwh_max"] = df["kwh_max"].replace(999999, np.inf)
    bloques = df[df["tipo_tarifa"] == "Residencial_Bloque"].sort_values("kwh_min")
    contiguos = (bloques["kwh_min"].iloc[1:].values == bloques["kwh_max"].iloc[:-1].values + 1).all()
    crecientes = bloques["precio_usd_kwh"].is_monotonic_increasing
    df.to_csv(LIMPIOS / "tarifas_residenciales.csv", index=False)
    rep.anotar("tarifas_residenciales.csv", "tarifas_arconel.csv", len(crudo), len(df), [
        "tope 999999 kWh reemplazado por infinito",
        f"bloques contiguos: {'sí' if contiguos else 'no'}; precios crecientes: {'sí' if crecientes else 'no'}"])
    return df


def precio_bloque(tarifas: pd.DataFrame, kwh_mes: float) -> float:
    """Precio del kWh en el bloque donde cae el consumo mensual (búsqueda en la tabla ordenada)."""
    b = tarifas[tarifas["tipo_tarifa"] == "Residencial_Bloque"].sort_values("kwh_min")
    fila = b[(b["kwh_min"] <= max(kwh_mes, 1)) & (b["kwh_max"] >= kwh_mes)]
    return float(fila["precio_usd_kwh"].iloc[0])


# --------------------------------------------------------------------------- 4. Aparatos
def limpiar_aparatos(rep: Reporte, tarifas: pd.DataFrame) -> pd.DataFrame:
    crudo = pd.read_csv(CRUDOS / "electrodomesticos.csv")
    df = crudo.copy()
    acciones = []
    calc = df["potencia_watts"] * df["horas_uso_sugerido"]
    errores = (~np.isclose(calc, df["consumo_diario_wh"])).sum()
    acciones.append(f"consumo diario = potencia x horas verificado ({errores} diferencias)")
    df["consumo_mensual_kwh"] = (calc * 30 / 1000).round(2)

    precio = precio_bloque(tarifas, 150)
    df["costo_mensual_usd"] = (df["consumo_mensual_kwh"] * precio).round(2)
    acciones.append(f"costos del archivo reemplazados por kWh x {precio} USD (bloque ARCONEL 101-150 kWh)")

    df = df.drop(columns=["costo_mensual_dignidad_usd", "costo_mensual_tramo_base_usd", "costo_mensual_arconel_2025_usd",
                          "consumo_diario_kwh", "apto_respaldo_bateria", "utilidad_mochila"])
    acciones.append("columnas duplicadas quitadas (texto 'apto_respaldo_bateria' = booleano 'apto_bateria')")
    df = df.rename(columns={"potencia_watts": "potencia_w", "horas_uso_sugerido": "horas_dia",
                            "utilidad_mochila_100": "utilidad_0_100", "eficiencia_y_normativa": "nota"})
    for c in ["apto_bateria", "apto_generador"]:
        df[c] = df[c].astype(str).str.lower().eq("true")
    df["tipo_fuente"] = df["fuente_oficial"].map(tipo_fuente)
    df["fuente_oficial"] = df["fuente_oficial"].str.replace(r"Propuesta \w+", "Estimación propia", regex=True)
    acciones.append("utilidad_0_100 es una ponderación definida por el equipo (se usa en la mochila)")
    df.to_csv(LIMPIOS / "aparatos.csv", index=False)
    rep.anotar("aparatos.csv", "electrodomesticos.csv", len(crudo), len(df), acciones)
    return df


# --------------------------------------------------------------------------- 5. Equipos de respaldo
def limpiar_equipos(rep: Reporte) -> pd.DataFrame:
    crudo = pd.read_csv(CRUDOS / "equipos_respaldo.csv")
    df = crudo.copy()
    calc = df["capacidad_nominal_wh"] * df["dod_pct"] / 100 * df["eficiencia_inversor_pct"] / 100
    dif = (calc - df["energia_util_wh"]).abs().max()
    df["energia_util_wh"] = calc.round(1)
    df["tipo_equipo"] = df["tipo_equipo"].replace({"Bateria": "Batería"})
    df.to_csv(LIMPIOS / "equipos_respaldo.csv", index=False)
    rep.anotar("equipos_respaldo.csv", "equipos_respaldo.csv", len(crudo), len(df), [
        f"energía útil = capacidad x profundidad de descarga x eficiencia (diferencia máx. con el archivo: {dif:.2f} Wh)",
        "en generadores la 'capacidad' es la energía de un tanque lleno (supuesto del equipo)"])
    return df


# --------------------------------------------------------------------------- 6. Cantones y agua (INEC Censo 2022)
def nivel_acceso(pct: float) -> str:
    if pct < 50:
        return "Crítico (<50 %)"
    if pct < 75:
        return "Bajo (50-75 %)"
    if pct < 90:
        return "Medio (75-90 %)"
    return "Alto (≥90 %)"


def limpiar_cantones(rep: Reporte) -> pd.DataFrame:
    crudo = pd.read_csv(CRUDOS / "cantones_agua.csv")
    df = crudo.copy()
    for c in ["provincia", "canton", "region", "empresa_distribuidora"]:
        df[c] = df[c].astype(str).str.strip()
    df["canton"] = df["canton"].str.replace("Alfredo Baquerizo Moreno (Juján)", "Alfredo Baquerizo Moreno (Jujan)", regex=False)
    fuera = (~df["porcentaje_red_publica"].between(0, 100)).sum()
    dup = df.duplicated(["provincia", "canton"]).sum()
    df = df.rename(columns={"porcentaje_red_publica": "red_publica_pct", "riesgo_agua_por_apagon": "riesgo_apagon_equipo"})
    df["hogares_con_red"] = (df["total_hogares"] * df["red_publica_pct"] / 100).round().astype(int)
    df["hogares_sin_red"] = df["total_hogares"] - df["hogares_con_red"]
    df["nivel_acceso"] = df["red_publica_pct"].map(nivel_acceso)
    df["empresa"] = df["empresa_distribuidora"].map(normalizar_empresa)
    df["fuente"] = "INEC - Censo de Población y Vivienda 2022"
    nacional = 100 * df["hogares_con_red"].sum() / df["total_hogares"].sum()
    df.to_csv(LIMPIOS / "cantones_agua.csv", index=False)
    rep.anotar("cantones_agua.csv", "cantones_agua.csv", len(crudo), len(df), [
        f"{len(df)} cantones, {df['provincia'].nunique()} provincias; duplicados: {dup}; porcentajes fuera de 0-100: {fuera}",
        "se calcularon hogares con y sin red pública y un nivel de acceso por rangos",
        f"control: el promedio ponderado nacional da {nacional:.1f} % (INEC reporta 84.2 %)",
        "riesgo_apagon_equipo es un criterio del equipo (ciudades grandes con bombeo = Alto)"])
    return df


# --------------------------------------------------------------------------- 7. CENACE (Excel)
def limpiar_cenace(rep: Reporte) -> dict[str, pd.DataFrame]:
    x24 = CRUDOS / "cenace" / "cenace_2024.xlsx"
    x25 = CRUDOS / "cenace" / "cenace_2025.xlsx"
    salida = {}

    # Plan de cortes por distribuidora: es UN día de ejemplo (Figura 18 del informe)
    ens = tabla_excel(x24, "Cortes_Por_Empresa", "Empresa Eléctrica de Distribución")
    ens = ens[~ens.iloc[:, 0].astype(str).str.contains("TOTAL|Resumen|Energía|Cumplimiento", na=False)]
    ens = ens.rename(columns={"empresa_electrica_de_distribucion": "empresa_original",
                              "energia_no_suministrada_real_mwh": "ens_real_mwh",
                              "programacion_pmse_mwh": "ens_programada_mwh"})
    ens = ens[ens["ens_real_mwh"].notna()].copy()
    ens["empresa"] = ens["empresa_original"].map(normalizar_empresa)
    ens[["ens_real_mwh", "ens_programada_mwh"]] = ens[["ens_real_mwh", "ens_programada_mwh"]].astype(float)
    ens["cumplimiento_pct"] = (100 * ens["ens_real_mwh"] / ens["ens_programada_mwh"]).round(1)
    ens["participacion_pct"] = (100 * ens["ens_real_mwh"] / ens["ens_real_mwh"].sum()).round(2)
    ens = ens[["empresa", "ens_real_mwh", "ens_programada_mwh", "cumplimiento_pct", "participacion_pct"]].sort_values("ens_real_mwh", ascending=False)
    ens["nota"] = "Seguimiento de un día del plan de cortes 2024 (CENACE, Figura 18)"
    ens.to_csv(LIMPIOS / "cenace_cortes_distribuidora_dia_2024.csv", index=False)
    salida["ens"] = ens
    rep.anotar("cenace_cortes_distribuidora_dia_2024.csv", "cenace_2024.xlsx", 19, len(ens), [
        "fila TOTAL y resumen quitados", "% cumplimiento y participación recalculados",
        f"suma = {ens['ens_real_mwh'].sum():,.2f} MWh (el informe da 27.482,42): es un día de ejemplo, no el total del año"])

    curva = tabla_excel(x24, "Curva_Horaria_Nacional", "Hora")
    curva = curva[curva["hora"].astype(str).str.match(r"\d{2}h00")].copy()
    curva["hora"] = curva["hora"].str[:2].astype(int)
    curva.columns = ["hora", "carga_desconectada_mw", "programada_pmse_mw", "programada_cenace_mw"]
    curva = curva.astype(float).astype({"hora": int})
    curva["valores_aproximados"] = True
    curva.to_csv(LIMPIOS / "cenace_curva_horaria_2024.csv", index=False)
    salida["curva"] = curva
    rep.anotar("cenace_curva_horaria_2024.csv", "cenace_2024.xlsx", 24, len(curva), [
        "fila PROMEDIO quitada", "hora '00h00' convertida a número", "valores leídos del gráfico: marcados como aproximados"])

    gen = tabla_excel(x24, "Ingreso_Generacion_Tabla5", "Nombre de la Central / Unidad")
    gen = gen[gen["potencia_mw"].notna()].copy()
    gen["fecha_ingreso"] = gen["fecha_de_ingreso"].map(fecha_es)
    gen["central"] = gen["nombre_de_la_central_unidad"].str.replace("*", "", regex=False).str.strip()
    gen = gen[["central", "fecha_ingreso", "tipo_de_generacion", "modalidad_arriendo_compra", "potencia_mw"]].rename(
        columns={"tipo_de_generacion": "tipo", "modalidad_arriendo_compra": "modalidad"}).sort_values("fecha_ingreso")
    gen.to_csv(LIMPIOS / "cenace_generacion_estiaje.csv", index=False)
    salida["generacion"] = gen
    rep.anotar("cenace_generacion_estiaje.csv", "cenace_2024.xlsx", 10, len(gen), [
        "fechas en texto ('19-sep-24', '19-sep-2024 / 21-oct-2024') convertidas a fecha", "asteriscos quitados del nombre"])

    hd = tabla_excel(x25, "Horas_Desconexion_2025_Fig11", "Ranking")
    hd = hd[pd.to_numeric(hd["ranking"], errors="coerce").notna()].copy()
    hd["empresa"] = hd["empresa_electrica_de_distribucion"].map(normalizar_empresa)
    hd["horas_desconexion"] = hd["horas_de_desconexion_h"].astype(float)
    hd["participacion_pct"] = (100 * hd["horas_desconexion"] / hd["horas_desconexion"].sum()).round(1)
    hd = hd[["empresa", "horas_desconexion", "participacion_pct"]]
    hd.to_csv(LIMPIOS / "cenace_horas_desconexion_2025.csv", index=False)
    salida["desconexion"] = hd
    rep.anotar("cenace_horas_desconexion_2025.csv", "cenace_2025.xlsx", 20, len(hd), [
        "fila TOTAL quitada", f"total calculado: {hd['horas_desconexion'].sum():.0f} h", "participación recalculada"])

    dem = tabla_excel(x25, "Demanda_Mensual_GWh_2025", "Empresa Distribuidora / Agente")
    dem = dem[~dem.iloc[:, 0].astype(str).str.contains("TOTAL", na=False)]
    meses = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
    dem = dem.rename(columns={"empresa_distribuidora_agente": "agente"})
    larga = dem.melt(id_vars="agente", value_vars=meses, var_name="mes_txt", value_name="demanda_gwh")
    larga["mes"] = larga["mes_txt"].map(MESES)
    larga["demanda_gwh"] = larga["demanda_gwh"].astype(float)
    larga["empresa"] = larga["agente"].map(normalizar_empresa)
    larga = larga[["agente", "empresa", "mes", "demanda_gwh"]].sort_values(["agente", "mes"])
    larga.to_csv(LIMPIOS / "cenace_demanda_mensual_2025.csv", index=False)
    salida["demanda"] = larga
    rep.anotar("cenace_demanda_mensual_2025.csv", "cenace_2025.xlsx", len(dem), len(larga), [
        "tabla ancha (12 columnas de meses) convertida a formato largo con melt",
        f"total anual calculado: {larga['demanda_gwh'].sum():,.2f} GWh (el informe da 32.650,66 GWh)"])

    ie = tabla_excel(x25, "Imp_Exp_PuntosEntrega_2025", "Mes (2025)")
    ie = ie[ie["mes_2025"].astype(str).str.lower().str[:3].isin(MESES)].iloc[:, :3].copy()
    ie.columns = ["mes", "importacion_gwh", "exportacion_gwh"]
    ie["mes"] = ie["mes"].str.lower().str[:3].map(MESES)
    ie[["importacion_gwh", "exportacion_gwh"]] = ie[["importacion_gwh", "exportacion_gwh"]].astype(float)
    ie["saldo_neto_gwh"] = ie["importacion_gwh"] - ie["exportacion_gwh"]
    ie.to_csv(LIMPIOS / "cenace_intercambios_2025.csv", index=False)
    salida["intercambios"] = ie
    rep.anotar("cenace_intercambios_2025.csv", "cenace_2025.xlsx", 13, len(ie), [
        "se separó la tabla de meses de la tabla de agentes (venían en la misma hoja)", "saldo neto calculado"])
    return salida


# --------------------------------------------------------------------------- 8. Validación cruzada
def validar_fuentes(balance: pd.DataFrame, demanda: pd.DataFrame) -> pd.DataFrame:
    """Compara la energía que ARCONEL dice que recibió cada distribuidora con la demanda de CENACE."""
    b = balance.assign(recibida_sni_mwh=balance["recibida_mem_mwh"] + balance["recibida_extra_alta_tension_mwh"].fillna(0))
    a = b.groupby(["empresa", "mes"], as_index=False)["recibida_sni_mwh"].sum()
    a["arconel_gwh"] = a["recibida_sni_mwh"] / 1000
    c = demanda.dropna(subset=["empresa"]).groupby(["empresa", "mes"], as_index=False)["demanda_gwh"].sum()
    m = a.merge(c, on=["empresa", "mes"], how="inner")
    m["diferencia_gwh"] = (m["arconel_gwh"] - m["demanda_gwh"]).round(3)
    m.to_csv(LIMPIOS / "validacion_arconel_vs_cenace.csv", index=False)
    return m


# --------------------------------------------------------------------------- todo junto
def ejecutar() -> dict:
    LIMPIOS.mkdir(parents=True, exist_ok=True)
    rep = Reporte()
    balance = limpiar_balance(rep)
    cortes = limpiar_cortes(rep)
    tarifas = limpiar_tarifas(rep)
    aparatos = limpiar_aparatos(rep, tarifas)
    equipos = limpiar_equipos(rep)
    cantones = limpiar_cantones(rep)
    cenace = limpiar_cenace(rep)
    val = validar_fuentes(balance, cenace["demanda"])
    exactas = int((val["diferencia_gwh"].abs() <= 0.01).sum())
    rep.anotar("validacion_arconel_vs_cenace.csv", "balance + cenace_2025.xlsx", len(val), len(val), [
        f"{exactas} de {len(val)} pares empresa-mes coinciden (±0,01 GWh) entre ARCONEL y CENACE",
        f"diferencia máxima: {val['diferencia_gwh'].abs().max():.2f} GWh",
        "energía comparada = recibida del MEM + recibida en extra alta tensión (así la reporta CENACE)",
        "Galápagos no está en el sistema interconectado: no aparece en CENACE"])
    reporte = rep.a_dataframe()
    reporte.to_csv(LIMPIOS / "reporte_limpieza.csv", index=False)
    return {"balance": balance, **cortes, "tarifas": tarifas, "aparatos": aparatos, "equipos": equipos,
            "cantones": cantones, **cenace, "validacion": val, "reporte": reporte}


if __name__ == "__main__":
    tablas = ejecutar()
    pd.set_option("display.max_colwidth", 140)
    print(tablas["reporte"][["tabla_limpia", "filas_entrada", "filas_salida"]].to_string(index=False))
    print(f"\nTablas limpias en {LIMPIOS}")
