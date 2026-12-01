# Análisis de los cortes de luz y de agua en Ecuador · WattPlan

**Proyecto final del módulo de Python · Samsung Innovation Campus · Aula EC-B**
**Equipo PyCrew:** Adrián Montoya (líder) · María José Samaniego · Fernando Oliva · Alexander Colta Anrango · César Vallejo

El proyecto analiza datos oficiales de los cortes de luz y de agua en Ecuador (2024–2026), del consumo eléctrico de
los hogares y del acceso al agua en los 221 cantones. Con ese análisis construimos **WattPlan**, una aplicación web
hecha en Python que le dice a cada familia qué batería o generador necesita, qué aparatos conectar primero y cuánta
agua guardar. Al final, el hogar descarga su plan en PDF.

---

## 1. El problema

- Entre el 23 de septiembre y el 19 de diciembre de 2024 Ecuador tuvo **691 horas sin luz**, con cortes de
  **hasta 14 horas diarias** (El Universo; BCE, *Apuntes de Economía* No. 77).
- El Banco Central estimó pérdidas por **USD 1.916 millones (−1,4 % del PIB)**.
- El racionamiento terminó el 25 de marzo de 2025 (CENACE), pero el **16 de noviembre de 2026** el Cenace volvió a
  disponer racionamientos de emergencia.
- **Sin luz no hay bombeo:** en 2024, 416.000 personas en Quito estuvieron en riesgo de quedarse sin agua.
- Según el Censo 2022, **825.852 hogares** no tienen agua por red pública, y **28 cantones** están por debajo del 50 %.

## 2. Objetivos

**General:** analizar los cortes de luz y de agua en Ecuador (2024–2026) y el acceso de los hogares a estos servicios
para construir una herramienta en Python que calcule el respaldo energético y la reserva de agua de cada familia.

**Específicos:**
1. **Luz:** analizar los patrones de consumo eléctrico residencial y los cortes de luz de 2024 a 2026, para proponer
   medidas de ahorro y estimar el respaldo de energía que necesita un hogar.
2. **Agua:** analizar los cortes de agua de 2024 a 2026 y el acceso al agua por red pública en los 221 cantones, para
   estimar la reserva que necesita un hogar según los niveles de la OMS.

## 3. Flujo de datos

```
datos/crudos/            8 archivos que reunió el equipo (CENACE, ARCONEL, INEC, BCE...)
   │  python -m analisis.limpieza        pandas: renombrar, tipar, quitar totales, validar
   ▼
datos/limpios/           16 tablas limpias + reporte_limpieza.csv (bitácora)
   │  python -m analisis.exploracion     estadística + 12 figuras con matplotlib
   ▼
resultados/              figuras/*.png + resumen.json
   │  python app.py                       Flask: API en JSON y PDF
   ▼
Navegador                WattPlan: Luz, Agua y «Ecuador en datos»
```

El informe del análisis, con las figuras y los hallazgos, está en [`docs/INFORME.md`](docs/INFORME.md).

## 4. Cómo ejecutarlo

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate       macOS / Linux:  source .venv/bin/activate
pip install -r requirements.txt

python -m analisis.limpieza      # 1. limpia los datos crudos   → datos/limpios/
python -m analisis.exploracion   # 2. análisis y figuras         → resultados/
python app.py                    # 3. abre http://127.0.0.1:5000
python -m pytest -q              # 50 pruebas automáticas
```

Las tablas limpias y las figuras ya están en el repositorio; si se borran, la app las vuelve a generar sola.

## 5. Qué hace la aplicación

| Sección | Qué responde |
|---|---|
| **Luz · Tu hogar** | Cuánto consume la casa y cuánto paga con la tarifa por bloques de ARCONEL |
| **Luz · Tu plan** | Qué batería, inversor o generador necesita para un corte de *n* horas y qué conectar primero (mochila con programación dinámica) |
| **Luz · Los cortes** | Cronología de los cortes de 2024 y 2026 |
| **Agua · Tu reserva** | Cuántos litros y bidones guardar según personas, días y nivel de la OMS |
| **Agua · Los cortes** | Cortes de agua 2024–2026 y su relación con los apagones |
| **Ecuador en datos** | Hallazgos del análisis y buscador de cantón con días de reserva sugeridos |
| **PDF** | Plan de luz y plan de agua del hogar, listos para imprimir |

## 6. Temas del curso aplicados

| Tema | Dónde |
|---|---|
| Python básico, estructuras de datos | Todo el núcleo (`wattplan_core/`) |
| Funciones, clausuras y clases | `Aparato`, `Hogar`, `TarifaEscalonada`, `ReservaAgua`, `Reporte` (dataclass de la limpieza) |
| Ordenamiento | `merge_sort`, `quick_sort`, `insertion_sort` hechos a mano (`algoritmos.py`) |
| Búsqueda y resolución de problemas | Búsqueda binaria del bloque de tarifa; mochila 0/1 dinámica y voraz |
| Limpieza de datos con pandas | `analisis/limpieza.py`: `rename`, `to_numeric`, `to_datetime`, `str.extract` con regex, `melt`, `merge` |
| Estadística | `groupby`, `pivot_table`, `describe`, `crosstab`, correlación con NumPy |
| Visualización | `analisis/exploracion.py`: 12 figuras con matplotlib |
| Desarrollo web | Flask (API JSON), ReportLab (PDF) |
| Pruebas | 50 pruebas con pytest |

## 7. Estructura del repositorio

```
WattPlan/
├── app.py                 Servidor Flask (página, API JSON y PDF)
├── requirements.txt
├── analisis/              limpieza.py y exploracion.py (pipeline de datos)
├── api/                   servicios.py (luz y agua), ecuador.py (análisis), pdf.py
├── wattplan_core/         Núcleo: modelos, algoritmos, cálculos, agua, análisis
├── datos/
│   ├── crudos/            Archivos tal como los encontró el equipo (no se editan)
│   ├── limpios/           Tablas estandarizadas + bitácora de limpieza
│   └── app/               Tablas de referencia que usa la app (cada fila con su fuente)
├── resultados/            Figuras y resumen del análisis
├── static/, templates/    Interfaz (HTML, CSS y JavaScript)
├── tests/                 Pruebas automáticas
└── docs/                  Informe, fuentes, guion del pitch y del video, guía de commits
```

## 8. Reglas de los datos

- Columnas en `minusculas_con_guion_bajo`, unidades en el nombre (`_mwh`, `_pct`, `_horas`) y fechas `AAAA-MM-DD`.
- Los archivos de `datos/crudos/` **no se modifican**: toda corrección queda en código y en la bitácora.
- Cada fila conserva su fuente y se marca si es oficial, de prensa o una estimación del equipo.
- Las cifras de prensa de 2026 que no pudimos confirmar quedan con `verificado = False`.

## 9. Limitaciones

- La curva por hora del CENACE corresponde a un día de seguimiento del plan de cortes y sus valores se leyeron del gráfico.
- Los puntos de utilidad de cada aparato (mochila) son una decisión del equipo, no un dato oficial.
- Los litros por persona son normas generales; el consumo real cambia con el clima y las costumbres.
- La planilla estimada incluye energía y comercialización, no alumbrado público ni tasas municipales.

## 10. Equipo y créditos

Adrián Montoya · María José Samaniego · Fernando Oliva · Alexander Colta Anrango · César Vallejo
Fuentes completas en [`docs/FUENTES.md`](docs/FUENTES.md). Cómo subimos el código: [`docs/COMMITS.md`](docs/COMMITS.md).
