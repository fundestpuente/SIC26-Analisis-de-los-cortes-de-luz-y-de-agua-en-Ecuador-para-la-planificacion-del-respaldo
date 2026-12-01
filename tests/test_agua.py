"""Pruebas del módulo de agua."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from wattplan_core import agua, datos  # noqa: E402


def usos():
    return agua.crear_usos(datos.cargar_agua_usos())


def test_reserva_basica():
    r = agua.ReservaAgua(personas=4, dias=3, litros_persona_dia=15)
    assert r.litros_diarios == 60
    assert r.litros_totales == pytest.approx(60 * 3 * 1.10)
    assert r.bidones == 10  # 198 L / 20 L -> 10 bidones
    assert r.dias_que_alcanza(120) == pytest.approx(2)


def test_reserva_validaciones():
    with pytest.raises(ValueError):
        agua.ReservaAgua(0, 1, 15)
    with pytest.raises(ValueError):
        agua.ReservaAgua(1, 0, 15)


def test_reparto_esfera_cubre_lo_esencial():
    filas = agua.reparto_por_uso(usos(), 15)
    por_uso = {f["uso"]: f for f in filas}
    assert por_uso["Beber"]["porcentaje"] == 100
    assert por_uso["Cocinar"]["porcentaje"] == 100
    assert sum(f["cubierto"] for f in filas) == pytest.approx(15)


def test_priorizar_reserva_beber_primero():
    plan = agua.priorizar_reserva(usos(), personas=4, dias=3, litros_guardados=100)
    nombres = {u.nombre for u, _ in plan.cubiertos}
    assert "Beber" in nombres
    assert plan.litros_usados <= 100
    voraz = agua.priorizar_reserva(usos(), 4, 3, 100, metodo="voraz")
    assert plan.valor >= voraz.valor


def test_simular_tanque_llega_a_cero():
    sim = agua.simular_tanque(200, personas=4, litros_persona_dia=50, dias=2, paso_horas=6)
    assert sim["litros"].iloc[0] == 200
    assert sim["litros"].iloc[-1] == 0
    assert sim["litros"].is_monotonic_decreasing


def test_cortes_agua_con_fuentes():
    df = datos.cargar_cortes_agua()
    assert df["fuente_url"].str.startswith("http").all()
    res = agua.resumen_cortes_agua(df)
    assert res["eventos"] == len(df) and res["por_apagon_pct"] > 0
