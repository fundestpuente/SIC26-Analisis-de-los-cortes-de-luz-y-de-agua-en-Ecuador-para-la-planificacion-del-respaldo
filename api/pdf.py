"""
Planes descargables en PDF para los hogares (luz y agua).

Reciben los diccionarios que ya calcula ``api/servicios.py`` y los
convierten en una hoja clara: la respuesta primero, números grandes,
una lista de qué hacer y las fuentes. Se generan con reportlab.
"""

from __future__ import annotations

from datetime import datetime
from io import BytesIO
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (Image, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

RAIZ = Path(__file__).resolve().parent.parent
ICONO = RAIZ / "assets" / "icono.png"

TINTA = colors.HexColor("#0A0F1E")
TINTA_2 = colors.HexColor("#46536B")
TINTA_3 = colors.HexColor("#7D8AA3")
LINEA = colors.HexColor("#E3E8F1")
FONDO = colors.HexColor("#F3F6FB")
ACENTO = {"luz": colors.HexColor("#C77700"), "agua": colors.HexColor("#0891B2")}
SUAVE = {"luz": colors.HexColor("#FFF4E0"), "agua": colors.HexColor("#E3F6FA")}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]


def _n(v: float, dec: int = 0) -> str:
    return f"{v:,.{dec}f}"


def _estilos(seccion: str) -> dict[str, ParagraphStyle]:
    ac = ACENTO[seccion]
    return {
        "kicker": ParagraphStyle("k", fontName="Helvetica-Bold", fontSize=8.5, textColor=ac, leading=11, spaceAfter=4),
        "titulo": ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=21, textColor=TINTA, leading=25),
        "sub": ParagraphStyle("s", fontName="Helvetica", fontSize=10, textColor=TINTA_3, leading=14),
        "respuesta": ParagraphStyle("r", fontName="Helvetica-Bold", fontSize=13.5, textColor=TINTA, leading=19),
        "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=12.5, textColor=TINTA, leading=16, spaceBefore=11, spaceAfter=5),
        "texto": ParagraphStyle("x", fontName="Helvetica", fontSize=10, textColor=TINTA_2, leading=14.5),
        "check": ParagraphStyle("c", fontName="Helvetica", fontSize=10.5, textColor=TINTA, leading=15, alignment=TA_LEFT),
        "num": ParagraphStyle("n", fontName="Helvetica-Bold", fontSize=22, textColor=TINTA, leading=25),
        "etq": ParagraphStyle("e", fontName="Helvetica", fontSize=9, textColor=TINTA_3, leading=12),
        "celda": ParagraphStyle("cl", fontName="Helvetica", fontSize=9.5, textColor=TINTA, leading=12.5),
        "pie": ParagraphStyle("p", fontName="Helvetica", fontSize=8, textColor=TINTA_3, leading=11),
    }


def _encabezado(e: dict, seccion: str, titulo: str, subtitulo: str) -> list:
    hoy = datetime.now()
    marca = Table([[Image(str(ICONO), 13 * mm, 13 * mm) if ICONO.exists() else "",
                    Paragraph(f"<b>WattPlan</b><br/><font size=8 color='#7D8AA3'>{'Luz' if seccion == 'luz' else 'Agua'} · "
                              f"{hoy.day} de {MESES[hoy.month - 1]} de {hoy.year}</font>",
                              ParagraphStyle("m", fontName="Helvetica", fontSize=13, leading=15, textColor=TINTA))]],
                  colWidths=[16 * mm, 80 * mm], hAlign="LEFT")
    marca.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    return [marca, Spacer(1, 5 * mm), Paragraph(subtitulo.upper(), e["kicker"]), Paragraph(titulo, e["titulo"]), Spacer(1, 4 * mm)]


def _caja_respuesta(e: dict, seccion: str, html: str) -> Table:
    t = Table([[Paragraph(html, e["respuesta"])]], colWidths=[174 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), SUAVE[seccion]), ("BOX", (0, 0), (-1, -1), 0.8, ACENTO[seccion]),
        ("LEFTPADDING", (0, 0), (-1, -1), 14), ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING", (0, 0), (-1, -1), 12), ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
    ]))
    return t


def _cifras(e: dict, seccion: str, items: list[tuple[str, str]]) -> Table:
    celdas = [[Paragraph(v, e["num"]), Paragraph(t, e["etq"])] for v, t in items]
    fila = [Table([[c[0]], [c[1]]], colWidths=[(174 / len(items) - 4) * mm]) for c in celdas]
    for f in fila:
        f.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (0, 0), 10),
                               ("BOTTOMPADDING", (0, -1), (-1, -1), 10), ("BACKGROUND", (0, 0), (-1, -1), FONDO),
                               ("LINEABOVE", (0, 0), (-1, 0), 2.2, ACENTO[seccion])]))
    t = Table([fila], colWidths=[174 / len(items) * mm] * len(items))
    t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def _tabla(e: dict, encabezados: list[str], filas: list[list[str]], anchos: list[float], derecha: set[int] = frozenset()) -> Table:
    datos = [[Paragraph(f"<b>{h}</b>", e["etq"]) for h in encabezados]]
    datos += [[Paragraph(str(c), e["celda"]) for c in f] for f in filas]
    t = Table(datos, colWidths=[a * mm for a in anchos], repeatRows=1)
    estilo = [("LINEBELOW", (0, 0), (-1, -1), 0.5, LINEA), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
              ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("LEFTPADDING", (0, 0), (-1, -1), 4)]
    for i in derecha:
        estilo.append(("ALIGN", (i, 0), (i, -1), "RIGHT"))
    t.setStyle(TableStyle(estilo))
    return t


def _lista(e: dict, seccion: str, items: list[str]) -> list:
    """Lista para marcar a mano: una casilla vacía por tarea."""
    return [_Casillas([["", Paragraph(x, e["check"])] for x in items], ACENTO[seccion], e)]


class _Casillas(Table):
    """Tabla de tareas con una casilla dibujada en la primera columna."""

    def __init__(self, filas, color, e):
        super().__init__(filas, colWidths=[7 * mm, 167 * mm], hAlign="LEFT")
        self._color = color
        self.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                  ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]))

    def draw(self):
        super().draw()
        c = self.canv
        c.saveState()
        c.setStrokeColor(self._color)
        c.setLineWidth(1)
        y = self._height
        for alto in self._rowHeights:
            c.roundRect(0.5 * mm, y - 2.5 - 3.8 * mm, 3.6 * mm, 3.6 * mm, 0.8, stroke=1, fill=0)
            y -= alto
        c.restoreState()


def _fuentes(e: dict, fuentes: list[tuple[str, str]]) -> list:
    out = [Paragraph("Fuentes", e["h2"])]
    for texto, url in fuentes:
        dominio = url.split("/")[2].replace("www.", "") if "//" in url else url
        out.append(Paragraph(f"{texto} · <link href='{url}' color='#0891B2'><u>{dominio}</u></link>", e["pie"]))
    out += [Spacer(1, 3 * mm), Paragraph("WattPlan · Samsung Innovation Campus. "
                                          "Recomendaciones orientativas: la instalación eléctrica debe hacerla un electricista.", e["pie"])]
    return out


def _construir(historia: list, seccion: str = "luz") -> bytes:
    color = ACENTO[seccion]
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=14 * mm, bottomMargin=14 * mm,
                            title="Plan WattPlan", author="WattPlan")

    def pie(canvas, documento):
        canvas.saveState()
        canvas.setFillColor(color)
        canvas.rect(0, A4[1] - 4 * mm, A4[0], 4 * mm, stroke=0, fill=1)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(TINTA_3)
        canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Página {documento.page}")
        canvas.restoreState()

    doc.build(historia, onFirstPage=pie, onLaterPages=pie)
    return buf.getvalue()


# ---------------------------------------------------------------------------
def pdf_luz(p: dict) -> bytes:
    """``p`` es el resultado de ``servicios.plan_corte``."""
    e = _estilos("luz")
    h = []
    h += _encabezado(e, "luz", "Tu plan para el próximo corte de luz", "Plan de respaldo eléctrico")
    if p.get("vacio"):
        h.append(Paragraph("Elige en la app qué aparatos quieres mantener encendidos para generar tu plan.", e["texto"]))
        return _construir(h, "luz")
    h.append(_caja_respuesta(e, "luz", f"Para pasar {_n(p['horas'])} horas sin luz con {p['mantenidos']} aparatos necesitas "
                                         f"unos {_n(p['energia_wh'])} Wh: una batería de al menos {_n(p['bateria_wh'])} Wh "
                                         f"o un generador de {_n(p['inversor_w'])} W o más."))
    h.append(Spacer(1, 4 * mm))
    h.append(_cifras(e, "luz", [(f"{_n(p['energia_wh'])} Wh", "Energía para el corte"),
                                (f"{_n(p['bateria_wh'])} Wh", f"Batería recomendada ({p['quimica'].split(' ')[0].lower()})"),
                                (f"{_n(p['inversor_w'])} W", "Inversor o generador mínimo")]))

    h.append(Paragraph("Qué te conviene comprar", e["h2"]))
    filas = []
    for o, tipo in ((p.get("mejor_bateria"), "Batería (silenciosa)"), (p.get("mejor_generador"), "Generador (económico)")):
        if o:
            detalle = (f"Dura unas {_n(o['autonomia_h'], 1)} h. Recargarla cuesta USD {_n(o['costo_por_corte_usd'], 2)} por corte."
                       if o["tipo"] == "Batería" else
                       f"Gasta {_n(o['litros_por_corte'], 1)} L de gasolina por corte (USD {_n(o['costo_por_corte_usd'], 2)}). Úsalo siempre afuera.")
            filas.append([tipo, f"<b>{o['equipo']}</b><br/>{detalle}", f"USD {_n(o['precio_usd'])}"])
    if filas:
        h.append(_tabla(e, ["Opción", "Equipo", "Precio ref."], filas, [38, 106, 30], {2}))
    else:
        h.append(Paragraph("Ningún equipo del catálogo cubre esta carga. Prueba con menos aparatos o un corte más corto.", e["texto"]))

    h.append(Paragraph("Qué mantener encendido", e["h2"]))
    mantener = [x for x in p["hogar"] if x["mantener"] > 0]
    etiquetas = [f"{x['nombre']}" + (f"  <font color='#7D8AA3'>x{x['mantener']}</font>" if x["mantener"] > 1 else "") for x in mantener]
    mitad = (len(etiquetas) + 1) // 2
    pares = [[etiquetas[i], etiquetas[i + mitad] if i + mitad < len(etiquetas) else ""] for i in range(mitad)]
    h.append(_tabla(e, ["Aparato", "Aparato"], pares, [87, 87]))
    sim = p["simulacion"]
    fin = sim["puntos"][-1]["bateria_pct"]
    h.append(Spacer(1, 3 * mm))
    h.append(Paragraph(
        f"Con <b>{sim['bateria']}</b> te queda {_n(fin)} % de batería al terminar el corte." if sim["agotada_h"] is None else
        f"Con <b>{sim['bateria']}</b> la batería se agota a las {_n(sim['agotada_h'], 1)} h del corte.", e["texto"]))

    h.append(KeepTogether([Paragraph("Antes y durante el corte", e["h2"]), *_lista(e, "luz", [
        "Carga la batería, los celulares y las linternas antes del horario de corte.",
        "Abre la refrigeradora lo menos posible para que conserve el frío.",
        "Desconecta los aparatos sensibles y vuelve a encenderlos de a poco cuando regrese la luz.",
        "Nunca uses el generador dentro de la casa, el garaje o cerca de ventanas: produce monóxido de carbono.",
        "Pide a un electricista que haga la instalación del inversor o del generador.",
    ])]))
    h += _fuentes(e, [("Consumo de aparatos (tabla ENRE)", "https://www.argentina.gob.ar/enre/uso-eficiente-y-seguro/consumo-basico-electrodomesticos"),
                      ("Horas sin luz en 2024 (El Universo)", "https://www.eluniverso.com/noticias/economia/fin-apagones-ecuador-crisis-energetica-cuantas-horas-sin-luz-2024-nota/"),
                      ("Precio de la gasolina Extra, noviembre 2026 (Primicias)", "https://www.primicias.ec/economia/precios-gasolinas-diesel-reduccion-cinco-centavos-noviembre-136725/")])
    return _construir(h, "luz")


def pdf_agua(a: dict) -> bytes:
    """``a`` es el resultado de ``servicios.reserva_agua``."""
    e = _estilos("agua")
    dur = f"{_n(a['dias'] * 24)} horas" if a["dias"] < 1 else f"{_n(a['dias'], 1 if a['dias'] % 1 else 0)} día{'s' if a['dias'] != 1 else ''}"
    h = []
    h += _encabezado(e, "agua", "Tu plan de agua para el próximo corte", "Reserva de agua del hogar")
    h.append(_caja_respuesta(e, "agua", f"Para {a['personas']} persona{'s' if a['personas'] != 1 else ''} durante {dur} guarda unos "
                                          f"{_n(a['litros_totales'])} litros: {a['bidones']} bidones de 20 L "
                                          f"(o {_n(a['metros_cubicos'], 2)} m<super>3</super> en un tanque)."))
    h.append(Spacer(1, 5 * mm))
    h.append(_cifras(e, "agua", [(f"{_n(a['litros_totales'])} L", "Agua para guardar"), (str(a["bidones"]), "Bidones de 20 litros"),
                                 (f"{_n(a['litros_persona_dia'])} L", f"Por persona al día ({a['nivel_nombre'].lower()})")]))

    h.append(Paragraph("Cómo se reparte cada día, por persona", e["h2"]))
    h.append(_tabla(e, ["Uso", "Necesario", "Cubierto"], [[r["uso"], f"{_n(r['necesario'], 1)} L", f"{_n(r['cubierto'], 1)} L"]
                                                           for r in a["reparto"]], [110, 32, 32], {1, 2}))

    if a["guardado"] > 0:
        h.append(Paragraph(f"Lo que ya tienes: {_n(a['guardado'])} litros", e["h2"]))
        h.append(Paragraph(f"Te alcanza para unos <b>{_n(a['dias_alcanza'], 1)} días</b> al nivel elegido.", e["texto"]))
        filas = a["prioridad"]["dinamica"]["filas"]
        if filas:
            dias = max(1, -(-a["dias"] // 1))
            h.append(Spacer(1, 2 * mm))
            h.append(Paragraph("Si no alcanza para todo, cubre en este orden: " + ", ".join(
                f"{f['uso'].lower()} ({f['dias_cubiertos']} de {int(dias)} días)" for f in filas) + ".", e["texto"]))

    h.append(KeepTogether([Paragraph("Para guardar el agua de forma segura", e["h2"]), *_lista(e, "agua", [
        "Usa recipientes limpios, con tapa, de plástico apto para alimentos.",
        "Guárdalos en un lugar fresco, a la sombra y lejos de productos químicos.",
        "Separa el agua para beber y cocinar del agua para limpieza.",
        "Llena los recipientes antes del horario de corte anunciado por tu empresa de agua.",
        "Si tu casa usa bomba eléctrica, revisa también tu plan de luz en WattPlan.",
    ])]))
    h += _fuentes(e, [(f"Nivel elegido: {a['nivel_nombre']} ({a['fuente_nivel']})", a["fuente_nivel_url"]),
                      ("Cantidad mínima de agua en emergencias (Proyecto Esfera vía OPS)", "https://paho.org/sites/default/files/2019-12/Nota-tecnica-sobre-agua-saneamiento-higiene-08.pdf")])
    return _construir(h, "agua")
