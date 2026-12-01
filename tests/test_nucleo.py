"""Pruebas del núcleo de WattPlan. Ejecutar con:  python -m pytest -q"""

import random
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from wattplan_core import algoritmos as alg  # noqa: E402
from wattplan_core import analisis, calculos, datos, optimizador, simulacion  # noqa: E402
from wattplan_core.modelos import Aparato, Hogar, crear_calculadora_costo  # noqa: E402


# ---------------------------------------------------------------- algoritmos
@pytest.mark.parametrize("ordenar", [alg.merge_sort, alg.quick_sort, alg.insertion_sort])
@pytest.mark.parametrize("descendente", [False, True])
def test_ordenamientos_igual_a_sorted(ordenar, descendente):
    rng = random.Random(1)
    for _ in range(50):
        datos_ = [rng.randint(-100, 100) for _ in range(rng.randint(0, 40))]
        assert ordenar(datos_, descendente=descendente) == sorted(datos_, reverse=descendente)


def test_merge_sort_es_estable():
    pares = [("a", 1), ("b", 0), ("c", 1), ("d", 0)]
    assert alg.merge_sort(pares, clave=lambda p: p[1]) == [("b", 0), ("d", 0), ("a", 1), ("c", 1)]


def test_busqueda_binaria():
    limites = [0, 50, 100, 150]
    assert alg.busqueda_binaria_bloque(limites, 0) == 0
    assert alg.busqueda_binaria_bloque(limites, 49.9) == 0
    assert alg.busqueda_binaria_bloque(limites, 50) == 1
    assert alg.busqueda_binaria_bloque(limites, 999) == 3


def _mochila_fuerza_bruta(pesos, valores, cap):
    mejor = 0
    n = len(pesos)
    for mask in range(1 << n):
        p = sum(pesos[i] for i in range(n) if mask >> i & 1)
        if p <= cap:
            mejor = max(mejor, sum(valores[i] for i in range(n) if mask >> i & 1))
    return mejor


def test_mochila_optima_contra_fuerza_bruta():
    rng = random.Random(3)
    for _ in range(40):
        n = rng.randint(1, 10)
        pesos = [rng.randint(1, 20) * 5 for _ in range(n)]  # múltiplos de la resolución
        valores = [rng.choice([3, 20, 100]) for _ in range(n)]
        cap = rng.randint(10, 150)
        valor, idx = alg.mochila_01(pesos, valores, cap, resolucion=5)
        assert valor == _mochila_fuerza_bruta(pesos, valores, cap)
        assert sum(pesos[i] for i in idx) <= cap
        assert sum(valores[i] for i in idx) == valor


def test_voraz_nunca_excede_capacidad():
    pesos, valores = [10, 20, 30], [60, 100, 120]
    valor, idx = alg.seleccion_voraz(pesos, valores, 50)
    assert sum(pesos[i] for i in idx) <= 50
    # Ejemplo clásico donde la voraz no es óptima: logra 160 y la óptima 220
    assert valor == 160
    assert alg.mochila_01(pesos, valores, 50, resolucion=10)[0] == 220


# ---------------------------------------------------------------- modelos
def test_aparato_refrigeradora_enre():
    refri = Aparato("Refrigeradora", 200, 24, factor_uso=90 / 200)
    assert refri.energia_dia_wh() == pytest.approx(2160)
    assert refri.energia_mes_kwh() == pytest.approx(64.8)


def test_aparato_validaciones():
    with pytest.raises(ValueError):
        Aparato("X", 100, 25)
    with pytest.raises(ValueError):
        Aparato("X", 100, 2, prioridad="Urgente")
    with pytest.raises(ValueError):
        Aparato("", 100, 2)


def test_hogar_ranking_y_categorias():
    h = Hogar(aparatos=[Aparato("Foco", 9, 6, cantidad=4, categoria="Luz"),
                        Aparato("TV", 90, 5, categoria="Ocio"),
                        Aparato("Refri", 200, 24, factor_uso=0.45, prioridad="Esencial", categoria="Cocina")])
    assert [a.nombre for a in h.ranking_consumo()] == ["Refri", "TV", "Foco"]
    assert h.ranking_prioridad()[0].nombre == "Refri"
    assert set(h.consumo_por_categoria()) == {"Luz", "Ocio", "Cocina"}
    assert h.quitar("TV") and len(h) == 2


def test_tarifa_escalonada():
    tarifa = datos.cargar_tarifa()
    # 120 kWh = 50*0.091 + 50*0.093 + 20*0.095
    assert tarifa.costo_energia(120) == pytest.approx(50 * 0.091 + 50 * 0.093 + 20 * 0.095)
    assert tarifa.costo_total(0) == pytest.approx(1.41)
    assert tarifa.precio_marginal(120) == 0.095
    assert tarifa.precio_marginal(5000) == 0.6812
    calc = crear_calculadora_costo(tarifa)
    assert calc(143.36) == pytest.approx(tarifa.costo_total(143.36))
    calc(143.36)
    assert len(calc.cache) == 1  # la clausura reutilizó el resultado


# ---------------------------------------------------------------- cálculos
def test_generador_calibrado_con_ficha():
    assert calculos.consumo_generador_lph(2500, 1250) == pytest.approx(1.03)
    assert calculos.consumo_generador_lph(2500, 2500) == pytest.approx(1.72)
    litros, costo = calculos.costo_combustible(2500, 2500, 1, precio_galon=3.785411784)
    assert costo == pytest.approx(litros)


def test_requerimiento_y_bateria():
    refri = Aparato("Refri", 200, 24, factor_uso=0.45, factor_arranque=3, prioridad="Esencial")
    router = Aparato("Router", 12, 24, prioridad="Esencial")
    req = calculos.requerimiento([(refri, 8), (router, 8)], 8)
    assert req.energia_wh == pytest.approx(90 * 8 + 12 * 8)
    assert req.pico_arranque_w == pytest.approx(212 + 400)
    bat = calculos.bateria_necesaria_wh(req.energia_wh)
    assert bat > req.energia_wh
    assert calculos.autonomia_horas(bat, req.potencia_media_w) == pytest.approx(8 * 1.15)


def test_evaluar_equipos_y_optimizador():
    eq = datos.cargar_equipos().to_dict("records")
    refri = Aparato("Refri", 200, 24, factor_uso=0.45, factor_arranque=3, prioridad="Esencial")
    focos = Aparato("Foco", 9, 6, cantidad=4, prioridad="Importante")
    req = calculos.requerimiento([(refri, 8), (focos, 6)], 8)
    res = calculos.evaluar_equipos(eq, req, "Litio (LiFePO4)", 3.12, 0.095)
    assert any(r["cumple"] for r in res)
    plan = optimizador.optimizar([(refri, 8), (focos, 6)], 8, capacidad_wh=1200)
    assert plan.energia_usada_wh <= plan.energia_disponible_wh
    nombres = [ap.nombre for ap, _ in plan.elegidos]
    assert "Refri" in nombres  # lo esencial va primero


def test_simulacion_bateria():
    router = Aparato("Router", 12, 24)
    sim = simulacion.simular_bateria([(router, 4)], 4, capacidad_wh=100, paso_min=60)
    assert len(sim) == 5
    assert sim["bateria_pct"].iloc[0] == 100
    assert sim["reloj"].iloc[0] == "18:00"


# ---------------------------------------------------------------- datos reales
def test_reconstruccion_cortes_cercana_a_lo_reportado():
    diario = analisis.expandir_cortes_diarios(datos.cargar_cortes_2024())
    res = analisis.resumen_cortes(diario, reportado_h=691)
    assert res["dias"] == 88  # del 23 de septiembre al 19 de diciembre (inclusive)
    assert res["maximo_h"] == 14
    assert abs(res["diferencia_pct"]) < 5  # nuestra reconstrucción vs. El Universo
    assert not diario["fecha"].duplicated().any()


def test_catalogo_y_perfiles():
    cat = datos.cargar_catalogo()
    assert cat["factor_uso"].between(0, 1).all()
    assert cat["id"].is_unique
    for perfil in datos.PERFILES:
        filas = datos.hogar_desde_perfil(cat, perfil)
        assert filas and all(f["potencia_w"] > 0 for f in filas)


def test_encuesta_normalizar_y_resumen():
    # Tres filas escritas a mano solo para probar el formato (no se muestran en la app).
    filas = pd.DataFrame({
        "provincia": ["Guayas", "Pichincha", "Azuay"], "personas_hogar": [4, 3, 5], "horas_corte_max": [14, 10, 12],
        "tiene_respaldo": ["Sí", "No", "No"], "tipo_respaldo": ["UPS", "Ninguno", "Ninguno"],
        "aparato_prioritario": ["Refrigeradora", "Internet / router", "Refrigeradora"], "perdidas_usd": [40, 0, 25],
        "equipos_danados": ["No", "Sí", "No"], "presupuesto": ["USD 50 a 200", "Menos de USD 50", "USD 200 a 500"],
        "utilidad_app": [5, 4, 4]})
    largo = filas.rename(columns=analisis.COLUMNAS_ENCUESTA)
    largo.insert(0, "Marca temporal", "2026/11/21")
    norm = analisis.normalizar_encuesta(largo)
    assert analisis.faltantes_encuesta(norm) == []
    res = analisis.resumen_encuesta(norm)
    assert res["respuestas"] == 3 and round(res["pct_con_respaldo"]) == 33
