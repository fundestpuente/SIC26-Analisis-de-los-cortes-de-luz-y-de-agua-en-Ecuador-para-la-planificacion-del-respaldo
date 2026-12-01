"""
WattPlan · servidor web en Python (Flask).

Ejecuta:  python app.py   y abre  http://127.0.0.1:5000

Toda la lógica (cálculos, algoritmos, análisis con pandas) vive en Python:
``wattplan_core`` hace los cálculos y ``api/servicios.py`` los convierte en
JSON. El navegador solo dibuja los resultados (HTML, CSS y JavaScript en
``templates/`` y ``static/``).
"""

from __future__ import annotations

import io
import os

import pandas as pd
from flask import Flask, Response, jsonify, render_template, request

from api import ecuador, pdf
from api import servicios as sv
from wattplan_core import analisis

app = Flask(__name__)
app.json.ensure_ascii = False
app.json.sort_keys = False


def _json() -> dict:
    return request.get_json(silent=True) or {}


@app.get("/")
def inicio():
    return render_template("index.html")


# ----------------------------------------------------------------- Luz
@app.get("/api/luz/inicio")
def api_inicio_luz():
    return jsonify(sv.inicio_luz())


@app.get("/api/luz/catalogo")
def api_catalogo():
    return jsonify(sv.catalogo())


@app.post("/api/luz/hogar")
def api_hogar():
    return jsonify(sv.analizar_hogar(_json().get("items", [])))


def _plan(d: dict) -> dict:
    return sv.plan_corte(
        d.get("items", []), horas=d.get("horas", 8), mantener=d.get("mantener"), quimica=d.get("quimica", sv.QUIMICAS[0]),
        hora_inicio=d.get("hora_inicio", 18), precio_galon=d.get("precio_galon"),
        capacidad_opt=d.get("capacidad_opt", 1000), bateria_id=d.get("bateria_id"))


def _reserva(d: dict) -> dict:
    return sv.reserva_agua(d.get("personas", 4), d.get("dias", 3), d.get("nivel", "basico"), d.get("guardado", 200))


def _descarga_pdf(contenido: bytes, nombre: str) -> Response:
    return Response(contenido, mimetype="application/pdf",
                    headers={"Content-Disposition": f"attachment; filename={nombre}"})


@app.post("/api/luz/plan")
def api_plan():
    return jsonify(_plan(_json()))


@app.post("/api/luz/plan.pdf")
def api_plan_pdf():
    return _descarga_pdf(pdf.pdf_luz(_plan(_json())), "plan_de_luz_wattplan.pdf")


@app.get("/api/luz/cortes")
def api_cortes_luz():
    return jsonify(sv.cortes_luz())


# ----------------------------------------------------------------- Agua
@app.get("/api/agua/inicio")
def api_inicio_agua():
    return jsonify(sv.inicio_agua())


@app.post("/api/agua/reserva")
def api_reserva():
    return jsonify(_reserva(_json()))


@app.post("/api/agua/plan.pdf")
def api_reserva_pdf():
    return _descarga_pdf(pdf.pdf_agua(_reserva(_json())), "plan_de_agua_wattplan.pdf")


@app.get("/api/agua/cortes")
def api_cortes_agua():
    return jsonify(sv.cortes_agua())


# ----------------------------------------------------------------- Proyecto
@app.get("/api/ecuador")
def api_ecuador():
    return jsonify(ecuador.datos_ecuador())


@app.get("/api/ecuador/canton")
def api_canton():
    try:
        return jsonify(ecuador.canton(request.args.get("provincia", ""), request.args.get("canton", "")))
    except KeyError as e:
        return jsonify({"error": str(e)}), 404


@app.get("/api/proyecto")
def api_proyecto():
    return jsonify(sv.proyecto())


@app.post("/api/encuesta")
def api_encuesta():
    archivo = request.files.get("archivo")
    if archivo is None:
        return jsonify(sv.encuesta_guardada())
    try:
        df = pd.read_csv(io.BytesIO(archivo.read()))
    except Exception:  # noqa: BLE001 - cualquier archivo inválido
        return jsonify({"error": "No pudimos leer el archivo. Sube el CSV que exporta Google Forms."}), 400
    return jsonify(sv.analizar_encuesta(df))


@app.get("/api/encuesta/plantilla.csv")
def api_plantilla():
    csv = analisis.plantilla_encuesta().to_csv(index=False)
    return Response(csv, mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=plantilla_encuesta_wattplan.csv"})


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", 5000))
    print(f"\n  ⚡💧 WattPlan listo en  http://127.0.0.1:{puerto}\n")
    app.run(host="127.0.0.1", port=puerto, debug=os.environ.get("WATTPLAN_DEBUG") == "1")
