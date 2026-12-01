"""
Servicios de WattPlan: la capa que une el núcleo (``wattplan_core``) con la web.

Cada función recibe datos simples (números, listas, diccionarios), usa las
clases y algoritmos del núcleo y devuelve un diccionario listo para enviarse
como JSON al navegador. Así toda la lógica sigue en Python y la interfaz
solo dibuja los resultados.
"""

from __future__ import annotations

import math
from dataclasses import replace
from functools import lru_cache

import numpy as np
import pandas as pd

from wattplan_core import agua, algoritmos, analisis, calculos, datos, optimizador, reporte, simulacion
from wattplan_core.calculos import PROFUNDIDAD_DESCARGA
from wattplan_core.modelos import Hogar, crear_calculadora_costo

QUIMICAS = list(PROFUNDIDAD_DESCARGA)
AMBIENTES = ["Cocina", "Sala", "Dormitorio", "Baño", "Lavandería", "Patio y agua"]
ICONOS_AMBIENTE = {"Cocina": "🍳", "Sala": "🛋️", "Dormitorio": "🛏️", "Baño": "🛁", "Lavandería": "🧺",
                   "Patio y agua": "💧"}
DURACIONES_LUZ = [
    {"horas": 4, "titulo": "4 horas", "nota": "Mantenimiento 2026"},
    {"horas": 8, "titulo": "8 horas", "nota": "Promedio 2024"},
    {"horas": 14, "titulo": "14 horas", "nota": "Peor día 2024"},
]
DURACIONES_AGUA = [
    {"dias": 0.5, "titulo": "12 horas"},
    {"dias": 1, "titulo": "1 día"},
    {"dias": 3, "titulo": "3 días"},
    {"dias": 7, "titulo": "1 semana"},
]


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def limpiar(valor):
    """Convierte tipos de numpy/pandas a tipos de Python que JSON entiende."""
    if isinstance(valor, dict):
        return {str(k): limpiar(v) for k, v in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [limpiar(v) for v in valor]
    if isinstance(valor, (np.integer,)):
        return int(valor)
    if isinstance(valor, (np.floating, float)):
        v = float(valor)
        return None if math.isnan(v) or math.isinf(v) else round(v, 4)
    if isinstance(valor, (np.bool_,)):
        return bool(valor)
    if isinstance(valor, (pd.Timestamp,)):
        return valor.strftime("%Y-%m-%d")
    return valor


def registros(df: pd.DataFrame) -> list[dict]:
    return limpiar(df.to_dict("records"))


@lru_cache(maxsize=1)
def _catalogo() -> pd.DataFrame:
    return datos.cargar_catalogo()


@lru_cache(maxsize=1)
def _indicadores() -> dict:
    return datos.cargar_indicadores()


@lru_cache(maxsize=1)
def _indicadores_tabla() -> pd.DataFrame:
    return datos.cargar_indicadores_tabla().set_index("clave")


def _fuente(clave: str) -> str:
    return str(_indicadores_tabla().loc[clave, "fuente_url"])


def _indicador(clave: str, etiqueta: str, unidad: str, nota: str, decimales: int = 0) -> dict:
    return {"clave": clave, "etiqueta": etiqueta, "valor": float(_indicadores()[clave]), "unidad": unidad,
            "nota": nota, "decimales": decimales, "fuente": _fuente(clave)}


# ---------------------------------------------------------------------------
# Luz · inicio
# ---------------------------------------------------------------------------
def inicio_luz() -> dict:
    eventos = datos.cargar_eventos_2026().sort_values("fecha")
    return limpiar({
        "cifras": [
            _indicador("horas_sin_luz_2024", "Horas sin luz en 2024", "h", "Como 28 días seguidos"),
            _indicador("max_horas_dia_2024", "El peor día", "h", "Octubre de 2024"),
            _indicador("perdidas_bce_2024", "Pérdidas del país", "M USD", "Banco Central"),
            _indicador("deficit_cenace_nov2026", "Déficit previsto", "GWh", "Cenace, noviembre 2026", 2),
        ],
        "eventos": registros(eventos),
    })


# ---------------------------------------------------------------------------
# Luz · catálogo y hogar
# ---------------------------------------------------------------------------
def catalogo() -> dict:
    cat = _catalogo()
    aparatos = []
    for fila in cat.to_dict("records"):
        aparatos.append({
            "id": fila["id"], "nombre": fila["nombre"], "categoria": fila["categoria"],
            "ambiente": fila["ambiente"], "potencia_w": fila["potencia_w"],
            "consumo_wh_hora": fila["consumo_wh_hora"], "horas_dia": fila["horas_dia_sugeridas"],
            "prioridad": fila["prioridad_sugerida"], "fuente": fila["fuente"],
        })
    perfiles = {nombre: [{"id": k, "cantidad": v} for k, v in items.items()]
                for nombre, items in datos.PERFILES.items()}
    ambientes = [{"nombre": a, "icono": ICONOS_AMBIENTE[a], "total": int((cat["ambiente"] == a).sum())}
                 for a in AMBIENTES]
    return limpiar({"aparatos": aparatos, "perfiles": perfiles, "ambientes": ambientes,
                    "prioridades": ["Esencial", "Importante", "Prescindible"], "fuente_enre": datos.FUENTES["ENRE"]})


def construir_hogar(items: list[dict]) -> tuple[Hogar, dict]:
    """Crea un ``Hogar`` a partir de [{id, cantidad, horas_dia?, prioridad?}].

    Devuelve también un índice ``nombre -> id`` para responder con los ids.
    """
    indice = _catalogo().set_index("id")
    hogar = Hogar("Mi hogar")
    ids = {}
    for it in items or []:
        id_ap = str(it.get("id", ""))
        cantidad = int(it.get("cantidad") or 0)
        if id_ap not in indice.index or cantidad <= 0:
            continue
        horas = it.get("horas_dia")
        horas = None if horas is None else max(0.0, min(24.0, float(horas)))
        prioridad = it.get("prioridad") if it.get("prioridad") in ("Esencial", "Importante", "Prescindible") else None
        ap = datos.aparato_desde_catalogo(indice.loc[id_ap].to_dict(), cantidad=cantidad, horas_dia=horas,
                                          prioridad=prioridad)
        hogar.agregar(ap)
        ids[ap.nombre] = id_ap
    return hogar, ids


def _consejos(hogar: Hogar, tarifa) -> list[dict]:
    kwh = hogar.consumo_mensual_kwh()
    if kwh <= 0:
        return []
    precio = tarifa.precio_medio(kwh)
    idx = _catalogo().set_index("id")

    def ahorro(id_actual: str, id_mejor: str, horas: float, cantidad: int) -> tuple[float, float]:
        a, b = idx.loc[id_actual], idx.loc[id_mejor]
        kwh_mes = (a["consumo_wh_hora"] - b["consumo_wh_hora"]) * horas * 30 / 1000 * cantidad
        return kwh_mes, 100 * (1 - b["consumo_wh_hora"] / a["consumo_wh_hora"])

    consejos = []
    for ap in hogar.aparatos:
        if ap.nombre == idx.loc["refri", "nombre"]:
            k, p = ahorro("refri", "refri_inv", ap.horas_dia, ap.cantidad)
            consejos.append({"icono": "🧊", "titulo": "Refrigeradora inverter",
                             "texto": f"Gasta {p:.0f} % menos por hora: unos {k:,.1f} kWh menos al mes.",
                             "usd": k * precio})
        if ap.nombre == idx.loc["aire_9k", "nombre"]:
            k, p = ahorro("aire_9k", "aire_9k_inv", ap.horas_dia, ap.cantidad)
            consejos.append({"icono": "❄️", "titulo": "Aire acondicionado inverter",
                             "texto": f"{p:.0f} % menos consumo: {k:,.1f} kWh al mes.", "usd": k * precio})
        if ap.nombre in (idx.loc["tubo36", "nombre"], idx.loc["foco_ahorrador", "nombre"]):
            actual = "tubo36" if ap.nombre == idx.loc["tubo36", "nombre"] else "foco_ahorrador"
            k, p = ahorro(actual, "foco_led11", ap.horas_dia, ap.cantidad)
            consejos.append({"icono": "💡", "titulo": "Cambia a focos LED",
                             "texto": f"{p:.0f} % menos: {k:,.1f} kWh al mes.", "usd": k * precio})
    top = hogar.ranking_consumo()[:3]
    consejos.append({"icono": "📉", "titulo": "Tus tres mayores consumos",
                     "texto": ", ".join(f"{a.nombre} ({100 * a.energia_mes_kwh() / kwh:.0f} %)" for a in top)
                     + ". Una hora menos al día es el ahorro más rápido.", "usd": None})
    return consejos


def analizar_hogar(items: list[dict]) -> dict:
    hogar, ids = construir_hogar(items)
    tarifa = datos.cargar_tarifa()
    calcular = crear_calculadora_costo(tarifa)          # clausura con caché (Capítulo 3)
    kwh = hogar.consumo_mensual_kwh()
    promedio = float(_indicadores()["consumo_promedio_hogar"])
    ranking = []
    for ap in hogar.ranking_consumo():                   # merge sort hecho a mano (Capítulo 5)
        ranking.append({"id": ids[ap.nombre], "nombre": ap.nombre, "cantidad": ap.cantidad, "prioridad": ap.prioridad,
                        "categoria": ap.categoria, "kwh_mes": ap.energia_mes_kwh(),
                        "pct": 100 * ap.energia_mes_kwh() / kwh if kwh else 0, "usd_mes": calcular(ap.energia_mes_kwh())
                        if kwh else 0})
    categorias = algoritmos.merge_sort(list(hogar.consumo_por_categoria().items()), clave=lambda x: x[1],
                                       descendente=True)
    por_ambiente = {}
    indice = _catalogo().set_index("id")
    for ap in hogar.aparatos:
        amb = indice.loc[ids[ap.nombre], "ambiente"]
        por_ambiente[amb] = por_ambiente.get(amb, 0) + ap.cantidad
    tabla_tarifa = datos.cargar_tabla_tarifa()
    bloque = algoritmos.busqueda_binaria_bloque(tabla_tarifa["desde_kwh"].tolist(), kwh) if kwh > 0 else 0
    return limpiar({
        "aparatos": len(hogar),
        "unidades": sum(ap.cantidad for ap in hogar.aparatos),
        "kwh_mes": kwh,
        "kwh_dia": hogar.consumo_diario_kwh(),
        "usd_mes": tarifa.costo_total(kwh) if kwh else 0.0,
        "usd_energia": tarifa.costo_energia(kwh) if kwh else 0.0,
        "cargo_fijo": tarifa.cargo_fijo,
        "precio_marginal": tarifa.precio_marginal(kwh) if kwh else 0.0,
        "bloque": int(bloque) + 1,
        "bloques_total": int(len(tabla_tarifa)),
        "potencia_instalada_w": hogar.potencia_instalada_w(),
        "promedio_pais": promedio,
        "vs_promedio_pct": 100 * (kwh - promedio) / promedio if kwh else 0.0,
        "ranking": ranking,
        "categorias": [{"categoria": k, "kwh": v} for k, v in categorias],
        "por_ambiente": por_ambiente,
        "desglose": tarifa.desglose(kwh) if kwh else [],
        "consejos": _consejos(hogar, tarifa),
        "fuente_tarifa": "https://openei.org/IURDB/rate/view/685d697034732a7fdd084a9d",
    })


# ---------------------------------------------------------------------------
# Luz · plan para el corte
# ---------------------------------------------------------------------------
def plan_corte(items: list[dict], horas: float = 8, mantener: list[dict] | None = None,
               quimica: str = QUIMICAS[0], hora_inicio: int = 18, precio_galon: float | None = None,
               capacidad_opt: float = 1000, bateria_id: str | None = None) -> dict:
    hogar, ids = construir_hogar(items)
    tarifa = datos.cargar_tarifa()
    quimica = quimica if quimica in PROFUNDIDAD_DESCARGA else QUIMICAS[0]
    horas = max(1.0, min(48.0, float(horas)))
    precio_galon = float(precio_galon or _indicadores()["precio_gasolina_extra"])
    if mantener is None:
        mantener = [{"id": ids[ap.nombre], "cantidad": ap.cantidad} for ap in hogar.aparatos if ap.prioridad == "Esencial"]
    pedido = {str(m["id"]): int(m.get("cantidad") or 0) for m in mantener}

    aparatos_horas = []
    for ap in hogar.aparatos:
        unidades = min(pedido.get(ids[ap.nombre], 0), ap.cantidad)
        if unidades > 0:
            aparatos_horas.append((replace(ap, cantidad=unidades), min(ap.horas_dia, horas)))

    base = {"horas": horas, "quimica": quimica, "quimicas": QUIMICAS, "duraciones": DURACIONES_LUZ,
            "precio_galon": precio_galon,
            "hogar": [{"id": ids[ap.nombre], "nombre": ap.nombre, "cantidad": ap.cantidad, "prioridad": ap.prioridad,
                       "potencia_w": ap.potencia_w, "mantener": min(pedido.get(ids[ap.nombre], 0), ap.cantidad)}
                      for ap in hogar.ranking_prioridad()]}
    if not aparatos_horas:
        return limpiar({**base, "vacio": True})

    req = calculos.requerimiento(aparatos_horas, horas)
    bateria = calculos.bateria_necesaria_wh(req.energia_wh, quimica)
    inversor = calculos.potencia_inversor_w(req)
    kwh = hogar.consumo_mensual_kwh()
    precio_kwh = tarifa.precio_marginal(kwh) if kwh else 0.1
    equipos = datos.cargar_equipos()
    opciones = calculos.evaluar_equipos(equipos.to_dict("records"), req, quimica, precio_galon, precio_kwh)
    cap = dict(zip(equipos["id"], equipos["capacidad_wh"]))
    for o in opciones:
        o["capacidad_wh"] = cap.get(o["id"])
    opciones = algoritmos.quick_sort(opciones, clave=lambda o: (not o["cumple"], o["precio_usd"]))
    bats = [o for o in opciones if o["tipo"] == "Batería" and o["cumple"]]
    gens = [o for o in opciones if o["tipo"] == "Generador" and o["cumple"]]
    mejor_bat = bats[0] if bats else None
    mejor_gen = gens[0] if gens else None

    # Simulación de la batería elegida (o la más grande del catálogo)
    baterias = [o for o in opciones if o["tipo"] == "Batería"]
    elegida = next((o for o in baterias if o["id"] == bateria_id), None) or mejor_bat or max(
        baterias, key=lambda o: o["capacidad_wh"] or 0)
    sim = simulacion.simular_bateria(aparatos_horas, horas, float(elegida["capacidad_wh"]), quimica,
                                     int(hora_inicio) % 24, paso_min=10)
    agotada = simulacion.hora_de_agotamiento(sim)

    # Optimizador: programación dinámica vs. voraz con una batería limitada
    capacidad_opt = max(50.0, min(20000.0, float(capacidad_opt)))
    metodos = {}
    for clave in ("dinamica", "voraz"):
        r = optimizador.optimizar(aparatos_horas, horas, capacidad_opt, quimica, metodo=clave)
        metodos[clave] = {"nombre": r.metodo, "valor": r.valor, "energia_usada_wh": r.energia_usada_wh,
                          "energia_disponible_wh": r.energia_disponible_wh, "uso_pct": r.porcentaje_uso,
                          "tiempo_ms": r.tiempo_ms, "elegidos": optimizador.agrupar(r.elegidos),
                          "descartados": optimizador.agrupar(r.descartados)}

    # Costo acumulado en los 88 días de cortes de 2024
    n = 88
    costos = []
    for o in (mejor_bat, mejor_gen):
        if o:
            costos.append({"nombre": o["equipo"], "tipo": o["tipo"],
                           "serie": calculos.costo_acumulado(o["precio_usd"], o["costo_por_corte_usd"], n)})

    texto = reporte.generar_reporte(hogar, tarifa.costo_total(kwh) if kwh else 0.0, req, bateria, inversor, opciones,
                                    quimica)
    return limpiar({
        **base, "vacio": False,
        "mantenidos": sum(ap.cantidad for ap, _ in aparatos_horas),
        "energia_wh": req.energia_wh, "potencia_continua_w": req.potencia_continua_w,
        "pico_arranque_w": req.pico_arranque_w, "potencia_media_w": req.potencia_media_w,
        "bateria_wh": bateria, "inversor_w": inversor,
        "mejor_bateria": mejor_bat, "mejor_generador": mejor_gen, "opciones": opciones,
        "simulacion": {"bateria": elegida["equipo"], "bateria_id": elegida["id"],
                       "capacidad_wh": elegida["capacidad_wh"], "agotada_h": agotada,
                       "baterias": [{"id": o["id"], "nombre": o["equipo"], "capacidad_wh": o["capacidad_wh"]}
                                    for o in baterias],
                       "puntos": registros(sim[["hora_corte", "reloj", "carga_w", "bateria_pct"]])},
        "optimizador": {"capacidad_wh": capacidad_opt, **metodos},
        "costos": costos, "cortes_2024": n,
        "reporte": texto,
    })


# ---------------------------------------------------------------------------
# Luz · cortes 2024
# ---------------------------------------------------------------------------
def cortes_luz() -> dict:
    periodos = datos.cargar_cortes_2024()
    diario = analisis.expandir_cortes_diarios(periodos)
    resumen = analisis.resumen_cortes(diario, _indicadores()["horas_sin_luz_2024"])
    mes = analisis.cortes_por_mes(diario)
    semana = analisis.cortes_por_semana(diario)
    dist = analisis.distribucion_horas(diario)
    perdidas = datos.cargar_perdidas_sector().sort_values("perdida_millones_usd", ascending=False)
    dias = diario[["fecha", "horas_estimadas", "horas_min", "horas_max", "descripcion", "dia_semana", "fuente_url"]].copy()
    dias["dow"] = diario["fecha"].dt.dayofweek
    dias["semana"] = diario["semana"].dt.strftime("%Y-%m-%d")
    periodos_out = periodos.copy()
    for c in ("fecha_inicio", "fecha_fin"):
        periodos_out[c] = pd.to_datetime(periodos_out[c]).dt.strftime("%Y-%m-%d")
    return limpiar({
        "resumen": resumen,
        "por_mes": registros(mes),
        "por_semana": [{"semana": s.strftime("%d %b").lower(), "horas": h} for s, h in zip(semana["semana"], semana["horas"])],
        "distribucion": registros(dist),
        "dias": registros(dias),
        "perdidas": registros(perdidas),
        "periodos": registros(periodos_out),
        "eventos_2026": registros(datos.cargar_eventos_2026().sort_values("fecha")),
        "fuente_691": _fuente("horas_sin_luz_2024"),
    })


# ---------------------------------------------------------------------------
# Agua
# ---------------------------------------------------------------------------
def inicio_agua() -> dict:
    cortes = datos.cargar_cortes_agua().sort_values("fecha")
    return limpiar({
        "cifras": [
            _indicador("agua_quito_riesgo", "Personas en riesgo en Quito", "", "16 % de la ciudad, sept. 2024"),
            _indicador("agua_sectores_bombeo", "Sectores con bombeo afectados", "sectores", "Emergencia de Epmaps, oct. 2024"),
            _indicador("agua_guayaquil_pct", "Guayaquil con cortes", "%", "Zonas altas con bombeo, 2024"),
            _indicador("agua_oms_min", "Lo básico según la OMS", "L/día", "Por persona; rango 50 a 100 L"),
        ],
        "cortes": registros(cortes),
        "resumen": agua.resumen_cortes_agua(cortes),
    })


def reserva_agua(personas: int = 4, dias: float = 3, nivel: str = "basico", guardado: float = 200) -> dict:
    niveles = datos.cargar_agua_niveles()
    if nivel not in set(niveles["id"]):
        nivel = "basico"
    fila = niveles.set_index("id").loc[nivel]
    personas = max(1, min(30, int(personas)))
    dias = max(0.25, min(30.0, float(dias)))
    guardado = max(0.0, min(100000.0, float(guardado)))
    lppd = float(fila["litros_persona_dia"])
    reserva = agua.ReservaAgua(personas, dias, lppd)
    usos = agua.crear_usos(datos.cargar_agua_usos())
    habitual = float(_indicadores()["agua_dotacion_quito"])

    prioridad = {}
    for metodo in ("dinamica", "voraz"):
        plan = agua.priorizar_reserva(usos, personas, math.ceil(dias), guardado, metodo)
        res = plan.resumen()
        prioridad[metodo] = {"nombre": plan.metodo, "valor": plan.valor, "litros_usados": plan.litros_usados,
                             "filas": registros(res) if not res.empty else []}
    dias_alcanza = reserva.dias_que_alcanza(guardado)
    tanque = agua.simular_tanque(guardado, personas, lppd, max(dias, min(dias_alcanza, 30)) if guardado else dias)

    plan_md = "\n".join([
        "# Plan de agua WattPlan", "",
        f"- Personas: **{personas}**", f"- Días sin servicio: **{dias:g}**",
        f"- Nivel: **{fila['nombre']}** ({lppd:g} L por persona al día, {fila['fuente']})", "",
        f"## Guarda **{reserva.litros_totales:,.0f} litros**",
        f"- Son **{reserva.bidones} bidones de 20 L** o **{reserva.metros_cubicos:.2f} m³** en un tanque.",
        f"- Incluye un margen de {reserva.margen:.0%}.", "",
        "## Reparto por persona y día", "",
        "| Uso | Necesario (L) | Cubierto (L) |", "|---|---:|---:|",
        *[f"| {r['uso']} | {r['necesario']:.1f} | {r['cubierto']:.1f} |" for r in agua.reparto_por_uso(usos, lppd)],
        "", "Guarda el agua en recipientes limpios, tapados y lejos del sol. Fuentes: OMS/ONU, Proyecto Esfera (OPS), Epmaps.",
    ])
    return limpiar({
        "personas": personas, "dias": dias, "nivel": nivel, "guardado": guardado,
        "nivel_nombre": fila["nombre"], "litros_persona_dia": lppd, "fuente_nivel": fila["fuente"],
        "fuente_nivel_url": fila["fuente_url"],
        "litros_diarios": reserva.litros_diarios, "litros_totales": reserva.litros_totales,
        "bidones": reserva.bidones, "metros_cubicos": reserva.metros_cubicos, "margen": reserva.margen,
        "pct_habitual": 100 * lppd / habitual, "habitual": habitual,
        "dias_alcanza": dias_alcanza,
        "reparto": agua.reparto_por_uso(usos, lppd),
        "tanque": registros(tanque),
        "prioridad": prioridad,
        "usos": [{"nombre": u.nombre, "icono": u.icono, "prioridad": u.prioridad, "litros": u.litros_persona_dia}
                 for u in usos],
        "niveles": registros(niveles),
        "duraciones": DURACIONES_AGUA,
        "plan": plan_md,
    })


def cortes_agua() -> dict:
    df = datos.cargar_cortes_agua().sort_values("fecha", ascending=False)
    df["anio"] = df["fecha"].dt.year
    grupo = df["causa"].where(df["causa"].isin(["Apagón", "Sequía"]), "Operación o daños")
    matriz = pd.crosstab(df["anio"], grupo).reindex(columns=["Apagón", "Sequía", "Operación o daños"], fill_value=0)
    ciudades = sorted(set(df["ciudad"].str.split(" y ").explode()))
    return limpiar({
        "cortes": registros(df),
        "resumen": agua.resumen_cortes_agua(df),
        "matriz": {"anios": [int(a) for a in matriz.index], "causas": list(matriz.columns),
                   "valores": matriz.values.tolist()},
        "ciudades": ciudades,
    })


# ---------------------------------------------------------------------------
# Proyecto: equipo, temas del curso, ordenamiento en vivo, encuesta y fuentes
# ---------------------------------------------------------------------------
EQUIPO = ["Adrián Montoya", "María José Samaniego", "Fernando Oliva", "Alexander Colta Anrango", "César Vallejo"]
TEMAS = [
    {"capitulo": "2", "tema": "Python básico", "uso": "Validaciones, operaciones y formatos en modelos y servicios"},
    {"capitulo": "3", "tema": "Funciones, clausuras y clases", "uso": "Aparato, Hogar, TarifaEscalonada, ReservaAgua; clausura crear_calculadora_costo"},
    {"capitulo": "4", "tema": "Estructuras de datos", "uso": "Listas, diccionarios, tuplas y conjuntos en todo el núcleo"},
    {"capitulo": "5", "tema": "Ordenamiento", "uso": "merge sort, quick sort e inserción hechos a mano"},
    {"capitulo": "6", "tema": "Resolución de problemas", "uso": "Búsqueda binaria de bloques; mochila dinámica y voraz para luz y agua"},
    {"capitulo": "7", "tema": "Estadística y visualización", "uso": "groupby, pivot_table, describe, crosstab; gráficos"},
    {"capitulo": "7", "tema": "Limpieza de datos", "uso": "analisis/limpieza.py: 16 tablas limpias desde 8 archivos crudos del equipo"},
    {"capitulo": "7", "tema": "Matplotlib", "uso": "analisis/exploracion.py: 12 figuras que responden 7 preguntas"},
    {"capitulo": "8", "tema": "Mini proyecto de datos", "uso": "Cortes de luz y agua 2024-2026, acceso al agua en 221 cantones y encuesta"},
]


def proyecto() -> dict:
    fuentes = []
    for clave, r in _indicadores_tabla().iterrows():
        fuentes.append({"dato": r["descripcion"], "url": r["fuente_url"],
                        "seccion": "Agua" if clave.startswith("agua") else "Luz"})
    for r in datos.cargar_agua_niveles().itertuples():
        fuentes.append({"dato": f"{r.nombre}: {r.litros_persona_dia} L por persona al día ({r.fuente})", "url": r.fuente_url,
                        "seccion": "Agua"})
    fuentes.append({"dato": "Consumo de electrodomésticos (tabla ENRE)", "url": datos.FUENTES["ENRE"], "seccion": "Luz"})
    vistos, unicas = set(), []
    for f in fuentes:
        if f["url"] not in vistos:
            vistos.add(f["url"])
            unicas.append(f)
    equipo = [{"nombre": n, "iniciales": "".join(p[0] for p in n.split()[:2])} for n in EQUIPO]
    return limpiar({"equipo": equipo, "temas": TEMAS, "fuentes": unicas,
                    "objetivo": "Desarrollar en Python una herramienta web que ayude a los hogares a prepararse para "
                                "cortes de luz y de agua: dimensionar su respaldo y su reserva, y priorizar cuando no "
                                "alcanza, con datos oficiales de Ecuador."})


ENCUESTA_REAL = datos.CARPETA_DATOS / "encuesta_respuestas.csv"


def encuesta_guardada() -> dict:
    """Analiza las respuestas reales guardadas en datos/app/ (si el equipo ya las exportó de Google Forms)."""
    if not ENCUESTA_REAL.exists():
        return {"hay_datos": False, "preguntas": analisis.COLUMNAS_ENCUESTA}
    return analizar_encuesta(pd.read_csv(ENCUESTA_REAL))


def analizar_encuesta(df: pd.DataFrame) -> dict:
    df = analisis.normalizar_encuesta(df)
    faltan = analisis.faltantes_encuesta(df)
    conteos = {}
    for col, orden in [("tipo_respaldo", analisis.OPCIONES_RESPALDO), ("aparato_prioritario", analisis.OPCIONES_APARATO),
                       ("presupuesto", analisis.OPCIONES_PRESUPUESTO), ("provincia", None), ("utilidad_app", ["1", "2", "3", "4", "5"])]:
        if col in df:
            serie = df[col].dropna()
            if col == "utilidad_app":
                serie = serie.astype(int).astype(str)
            tabla = analisis.conteo(serie.to_frame(col), col, orden)
            conteos[col] = [{"etiqueta": r[col], "valor": r["respuestas"]} for r in tabla.to_dict("records")]
    cruce = {}
    if {"tiene_respaldo", "equipos_danados"} <= set(df.columns):
        ct = pd.crosstab(df["tiene_respaldo"], df["equipos_danados"])
        cruce = {"filas": list(ct.index), "columnas": list(ct.columns), "valores": ct.values.tolist()}
    return limpiar({"hay_datos": len(df) > 0, "faltan": faltan, "resumen": analisis.resumen_encuesta(df), "conteos": conteos,
                    "cruce": cruce, "preguntas": analisis.COLUMNAS_ENCUESTA})
