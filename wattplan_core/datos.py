"""
Carga de los datos reales desde la carpeta ``datos/app/``.

Cada CSV incluye la columna de fuente para que cualquier cifra se pueda
verificar. Ver también ``docs/FUENTES.md``.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .modelos import Aparato, TarifaEscalonada

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_DATOS = RAIZ / "datos" / "app"

FUENTES = {
    "ENRE": "https://www.argentina.gob.ar/enre/uso-eficiente-y-seguro/consumo-basico-electrodomesticos",
    "EQUIPO": "Estimación del equipo (dato de placa típico)",
}


def _leer(nombre: str, **kwargs) -> pd.DataFrame:
    ruta = CARPETA_DATOS / nombre
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró {ruta}. ¿Ejecutaste la app desde la carpeta del proyecto?")
    return pd.read_csv(ruta, **kwargs)


def cargar_catalogo() -> pd.DataFrame:
    """Catálogo de aparatos con potencia y consumo real por hora."""
    df = _leer("catalogo_aparatos.csv")
    df["factor_uso"] = (df["consumo_wh_hora"] / df["potencia_w"]).round(3)
    df["fuente_url"] = df["fuente"].map(FUENTES)
    return df


def cargar_tarifa() -> TarifaEscalonada:
    df = _leer("tarifa_residencial.csv")
    indicadores = cargar_indicadores()
    bloques = []
    for fila in df.itertuples(index=False):
        hasta = None if pd.isna(fila.hasta_kwh) else float(fila.hasta_kwh)
        bloques.append((float(fila.desde_kwh), hasta, float(fila.precio_usd_kwh)))
    return TarifaEscalonada(bloques, cargo_fijo=float(indicadores["cargo_comercializacion"]))


def cargar_tabla_tarifa() -> pd.DataFrame:
    return _leer("tarifa_residencial.csv")


def cargar_cortes_2024() -> pd.DataFrame:
    return _leer("cortes_2024.csv", parse_dates=["fecha_inicio", "fecha_fin"])


def cargar_eventos_2026() -> pd.DataFrame:
    return _leer("eventos_2026.csv", parse_dates=["fecha"])


def cargar_cortes_agua() -> pd.DataFrame:
    return _leer("cortes_agua.csv", parse_dates=["fecha"])


def cargar_agua_niveles() -> pd.DataFrame:
    return _leer("agua_niveles.csv")


def cargar_agua_usos() -> pd.DataFrame:
    return _leer("agua_usos.csv")


def cargar_equipos() -> pd.DataFrame:
    return _leer("equipos_respaldo.csv")


def cargar_perdidas_sector() -> pd.DataFrame:
    return _leer("perdidas_sector_2024.csv")


def cargar_indicadores_tabla() -> pd.DataFrame:
    return _leer("indicadores.csv")


def cargar_indicadores() -> dict[str, float]:
    df = cargar_indicadores_tabla()
    return dict(zip(df["clave"], df["valor"].astype(float)))


def aparato_desde_catalogo(fila: dict | pd.Series, cantidad: int = 1, horas_dia: float | None = None,
                           prioridad: str | None = None) -> Aparato:
    """Crea un ``Aparato`` a partir de una fila del catálogo."""
    return Aparato(
        nombre=str(fila["nombre"]),
        potencia_w=float(fila["potencia_w"]),
        horas_dia=float(fila["horas_dia_sugeridas"] if horas_dia is None else horas_dia),
        cantidad=int(cantidad),
        prioridad=str(fila["prioridad_sugerida"] if prioridad is None else prioridad),
        factor_uso=float(fila["consumo_wh_hora"]) / float(fila["potencia_w"]),
        factor_arranque=float(fila["factor_arranque"]),
        categoria=str(fila["categoria"]),
    )


# Perfiles de ejemplo para empezar rápido: id_catalogo -> cantidad
PERFILES: dict[str, dict[str, int]] = {
    "Departamento pequeño": {"refri": 1, "foco_led9": 4, "router": 1, "celular": 2, "tv_32_50": 1,
                             "vent_pie": 1, "licuadora": 1, "laptop": 1},
    "Familia de 4 personas": {"refri": 1, "foco_led9": 8, "router": 1, "celular": 4, "tv_32_50": 2,
                              "laptop": 2, "vent_pie": 2, "lavadora": 1, "microondas": 1,
                              "licuadora": 1, "bomba_05": 1, "plancha": 1},
    "Teletrabajo y estudio": {"refri_inv": 1, "foco_led11": 5, "router": 1, "celular": 3, "laptop": 2,
                              "pc": 1, "monitor": 2, "vent_techo": 1, "tv_32_50": 1},
    "Tienda de barrio": {"refri": 2, "congelador": 1, "foco_led11": 6, "tubo36": 2, "router": 1,
                         "celular": 1, "tv_24": 1, "vent_techo": 1, "sonido": 1},
}


def hogar_desde_perfil(catalogo: pd.DataFrame, perfil: str) -> list[dict]:
    """Filas (diccionarios) del inventario para un perfil de ejemplo."""
    indice = catalogo.set_index("id")
    filas = []
    for id_ap, cantidad in PERFILES[perfil].items():
        ap = aparato_desde_catalogo(indice.loc[id_ap].to_dict(), cantidad=cantidad)
        filas.append(ap.to_dict())
    return filas
