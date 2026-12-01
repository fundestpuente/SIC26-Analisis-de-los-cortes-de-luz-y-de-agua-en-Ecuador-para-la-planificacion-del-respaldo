"""Pruebas de la limpieza de datos, del análisis y de la sección «Ecuador en datos»."""

import json

import pandas as pd
import pytest

from analisis import exploracion, limpieza


@pytest.fixture(scope="module")
def tablas():
    return limpieza.ejecutar()


def test_nombres_de_empresas_unificados():
    assert limpieza.normalizar_empresa("CNEL EP - STO DOMINGO") == "CNEL Santo Domingo"
    assert limpieza.normalizar_empresa("CNEL-Guayas Los Ríos") == "CNEL Guayas Los Ríos"
    assert limpieza.normalizar_empresa("CNEL EP LOS RÍOS") == "CNEL Los Ríos"
    assert limpieza.normalizar_empresa("ELEPCO") == "E.E. Cotopaxi"
    assert limpieza.normalizar_empresa("EE. REGIONAL SUR") == "E.E. Regional Sur"


def test_snake_y_fechas_en_texto():
    assert limpieza.snake("Energía Recibida MEM MWh") == "energia_recibida_mem_mwh"
    assert limpieza.fecha_es("19-sep-2024 / 21-oct-2024") == pd.Timestamp("2024-09-19")
    assert limpieza.fecha_es("22-ene-25") == pd.Timestamp("2025-01-22")


def test_balance_sin_duplicados_y_fechas_coherentes(tablas):
    b = tablas["balance"]
    assert len(b) == 240 and b["empresa"].nunique() == 20
    assert not b.duplicated(["empresa", "mes"]).any()
    fechas = pd.to_datetime(b["fecha_demanda_max"]).dropna()
    assert (fechas.dt.year == 2025).all()
    assert b["fecha_inconsistente"].sum() == 2


def test_cantones_validos(tablas):
    c = tablas["cantones"]
    assert len(c) == 221 and c["provincia"].nunique() == 24
    assert c["red_publica_pct"].between(0, 100).all()
    assert (c["hogares_con_red"] + c["hogares_sin_red"] == c["total_hogares"]).all()
    nacional = 100 * c["hogares_con_red"].sum() / c["total_hogares"].sum()
    assert abs(nacional - 84.2) < 0.5          # INEC reporta 84,2 %


def test_racionamiento_extraido_del_texto(tablas):
    r = tablas["racionamiento_agua"]
    assert len(r) == 25 and r["horas_servicio_dia"].notna().all()
    assert r["horas_sin_servicio_mes"].between(0, 720).all()


def test_totales_coinciden_con_los_informes(tablas):
    assert abs(tablas["demanda"]["demanda_gwh"].sum() - 32650.66) < 1
    assert abs(tablas["ens"]["ens_real_mwh"].sum() - 27482.42) < 0.1
    assert tablas["desconexion"]["horas_desconexion"].sum() == 1484


def test_arconel_y_cenace_coinciden(tablas):
    v = tablas["validacion"]
    assert (v["diferencia_gwh"].abs() <= 0.01).mean() > 0.9


def test_aparatos_y_equipos(tablas):
    a, e = tablas["aparatos"], tablas["equipos"]
    assert ((a["potencia_w"] * a["horas_dia"] * 30 / 1000).round(2) == a["consumo_mensual_kwh"]).all()
    assert (e["energia_util_wh"] <= e["capacidad_nominal_wh"]).all()


def test_tarifa_por_bloque(tablas):
    assert limpieza.precio_bloque(tablas["tarifas"], 40) == 0.091
    assert limpieza.precio_bloque(tablas["tarifas"], 120) == 0.095


def test_analisis_produce_figuras_y_resumen(tablas):
    r = exploracion.ejecutar()
    assert len(r["figuras"]) == 12
    assert all((exploracion.FIGURAS / f).exists() for f in r["figuras"])
    m = r["luz"]["mochila"]
    assert m["programacion_dinamica"]["valor"] >= m["voraz"]["valor"]
    assert m["programacion_dinamica"]["wh"] <= m["capacidad_wh"]
    json.loads((exploracion.RESULTADOS / "resumen.json").read_text(encoding="utf-8"))


def test_api_ecuador_y_canton():
    from app import app
    c = app.test_client()
    d = c.get("/api/ecuador").get_json()
    assert d["kpis"]["cantones"] == 221 and len(d["curva_horaria"]) == 24
    m = c.get("/api/ecuador/canton?provincia=Manabí&canton=Olmedo").get_json()
    assert m["nivel_acceso"].startswith("Crítico") and m["dias_reserva_sugeridos"] == 5
    assert c.get("/api/ecuador/canton?provincia=X&canton=Y").status_code == 404
