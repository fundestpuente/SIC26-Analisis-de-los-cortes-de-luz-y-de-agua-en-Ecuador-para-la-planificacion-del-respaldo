"""Pruebas de la API web (Flask) con el cliente de pruebas: sin abrir el navegador."""

import io

import pytest

from app import app


@pytest.fixture()
def cliente():
    app.config["TESTING"] = True
    return app.test_client()


@pytest.fixture()
def familia(cliente):
    perfiles = cliente.get("/api/luz/catalogo").get_json()["perfiles"]
    return perfiles["Familia de 4 personas"]


def test_pagina_principal(cliente):
    r = cliente.get("/")
    assert r.status_code == 200 and b"WattPlan" in r.data


def test_hogar_familia(cliente, familia):
    h = cliente.post("/api/luz/hogar", json={"items": familia}).get_json()
    assert round(h["kwh_mes"]) == 206
    assert h["ranking"][0]["kwh_mes"] >= h["ranking"][-1]["kwh_mes"]   # merge sort descendente
    assert h["bloque"] >= 1


def test_plan_corte_coincide_con_el_caso_real(cliente, familia):
    p = cliente.post("/api/luz/plan", json={"items": familia, "horas": 8}).get_json()
    assert round(p["energia_wh"]) == 2040
    assert p["optimizador"]["dinamica"]["valor"] >= p["optimizador"]["voraz"]["valor"]
    assert p["simulacion"]["puntos"][0]["bateria_pct"] == 100


def test_plan_sin_aparatos(cliente):
    assert cliente.post("/api/luz/plan", json={"items": []}).get_json()["vacio"] is True


def test_reserva_agua(cliente):
    a = cliente.post("/api/agua/reserva", json={"personas": 4, "dias": 3, "nivel": "basico"}).get_json()
    assert a["litros_totales"] == 660 and a["bidones"] == 33


@pytest.mark.parametrize("ruta", ["/api/luz/inicio", "/api/luz/cortes", "/api/agua/inicio", "/api/agua/cortes",
                                  "/api/proyecto"])
def test_rutas_get(cliente, ruta):
    assert cliente.get(ruta).status_code == 200


def test_encuesta_sin_datos_ficticios(cliente):
    r = cliente.post("/api/encuesta").get_json()
    assert "conteos" not in r or r["hay_datos"]          # sin archivo real no se inventan respuestas
    malo = cliente.post("/api/encuesta", data={"archivo": (io.BytesIO(b"\x00\x01"), "x.csv")}, content_type="multipart/form-data")
    assert malo.status_code in (200, 400)


def test_pdf_de_luz_y_agua(cliente, familia):
    luz = cliente.post("/api/luz/plan.pdf", json={"items": familia, "horas": 8})
    agua = cliente.post("/api/agua/plan.pdf", json={"personas": 4, "dias": 3, "guardado": 200})
    for r in (luz, agua):
        assert r.status_code == 200 and r.mimetype == "application/pdf" and r.data[:4] == b"%PDF"
