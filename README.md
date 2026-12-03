<div align="center">

# ⚡ WattPlan 💧

### Análisis de los cortes de luz y de agua en Ecuador para la planificación del respaldo energético e hídrico de los hogares

**Proyecto final del módulo de Python · Samsung Innovation Campus · Aula EC-B**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3-000000?logo=flask&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2-150458?logo=pandas&logoColor=white)
![matplotlib](https://img.shields.io/badge/matplotlib-3-11557C)
![pytest](https://img.shields.io/badge/pruebas-50%20pasan-2E7D32?logo=pytest&logoColor=white)

</div>

---

## 📌 De qué trata

El proyecto analiza datos oficiales de los **cortes de luz y de agua en Ecuador (2024–2026)**, del consumo eléctrico de
los hogares y del **acceso al agua en los 221 cantones**. Con ese análisis construimos **WattPlan**, una aplicación web
hecha en Python que le dice a cada familia:

- 🔋 qué batería o generador necesita para un corte,
- 🔌 qué aparatos conviene mantener encendidos,
- 🚰 cuánta agua debe guardar,
- 📄 y le entrega su plan en PDF, listo para imprimir.

## 🚨 El problema

| | Dato | Fuente |
|---|---|---|
| ⏱️ | **691 horas sin luz** entre septiembre y diciembre de 2024 | El Universo |
| 📈 | Cortes de **hasta 14 horas diarias** (25 de octubre de 2024) | BCE, *Apuntes de Economía* No. 77 |
| 💸 | **USD 1.916 millones** en pérdidas, −1,4 % del PIB | Banco Central del Ecuador |
| 🔁 | **16 de noviembre de 2026:** el Cenace vuelve a disponer racionamientos de emergencia | Radio Pichincha / Cenace |
| 🚱 | **416.000 personas** en Quito en riesgo de quedarse sin agua por los apagones | EPMAPS / Expreso |
| 🏘️ | **825.852 hogares** sin agua por red pública; **28 cantones** por debajo del 50 % | INEC, Censo 2022 |

Cuando se va la luz, también se va el agua: las bombas se detienen y los barrios altos se quedan sin servicio.
Aun así, la mayoría de las familias no sabe cuánto le dura una batería, qué aparatos priorizar ni cuánta agua guardar.

## 🎯 Objetivos

**General:** analizar los cortes de luz y de agua en Ecuador (2024–2026) y el acceso de los hogares a estos servicios
para construir una herramienta en Python que calcule el respaldo energético y la reserva de agua de cada familia.

**Específicos:**

1. ⚡ **Luz:** analizar los patrones de consumo eléctrico residencial y los cortes de luz de 2024 a 2026, para proponer
   medidas de ahorro y estimar el respaldo de energía que necesita un hogar.
2. 💧 **Agua:** analizar los cortes de agua de 2024 a 2026 y el acceso al agua por red pública en los 221 cantones, para
   estimar la reserva que necesita un hogar según los niveles de la OMS.

## 🔄 Flujo de datos

```
📥 datos/crudos/      8 archivos oficiales (CENACE, ARCONEL, INEC, BCE...)
        │   python -m analisis.limpieza      → pandas: renombrar, tipar, quitar totales, validar
        ▼
🧹 datos/limpios/     16 tablas limpias + bitácora de limpieza
        │   notebooks/analisis_cortes_luz_agua.ipynb → análisis paso a paso
        │   python -m analisis.exploracion   → estadística y 12 figuras con matplotlib
        ▼
📊 resultados/        figuras + resumen.json
        │   python app.py                     → Flask: API en JSON y PDF
        ▼
🌐 Navegador          WattPlan: Luz, Agua y Ecuador en datos
```

## 🔍 Principales hallazgos

| | Hallazgo |
|---|---|
| 🕓 | La luz se cortaba más **entre las 16h y las 18h**: el doble de carga desconectada que en la madrugada |
| 🏭 | El país pierde el **15,9 %** de la energía en distribución; **CNEL Manabí pierde el 30,5 %** |
| 🔧 | **CNEL Guayas Los Ríos** concentró 492 de las 1.484 horas de desconexión de 2025 |
| 🔋 | Una batería de 1 kWh mantiene router, luces y cargadores **13 horas**; con la refrigeradora, solo **4** |
| 🧮 | Con la misma batería, la **programación dinámica** logra más utilidad que el algoritmo voraz (352 vs. 347 puntos) |
| 🗺️ | **Orellana (57 %), Manabí (61 %) y Esmeraldas (63 %)** son las provincias con menos agua por red |
| 🚰 | **25 cantones** racionaron el agua en 2024; en el cantón típico faltó 552 de las 720 horas del mes |

El análisis paso a paso está en el notebook [`notebooks/analisis_cortes_luz_agua.ipynb`](notebooks/analisis_cortes_luz_agua.ipynb)
y el informe con todas las figuras en [`docs/INFORME.md`](docs/INFORME.md).

### ✅ Validación de los datos

- ARCONEL y CENACE coinciden en **220 de 228** registros mensuales por empresa.
- El acceso al agua calculado con los 221 cantones da **84,1 %**; el INEC publica **84,2 %**.
- La demanda eléctrica de 2025 suma **32.650,62 GWh**; el informe del CENACE reporta 32.650,66 GWh.

## 🖥️ Qué hace la aplicación

| Sección | Qué responde |
|---|---|
| ⚡ **Luz · Tu hogar** | Cuánto consume la casa y cuánto paga con la tarifa por bloques de ARCONEL |
| ⚡ **Luz · Tu plan** | Qué batería, inversor o generador necesita y qué conectar primero |
| ⚡ **Luz · Los cortes** | Cronología de los cortes de 2024 y 2026 |
| 💧 **Agua · Tu reserva** | Cuántos litros y bidones guardar según personas, días y nivel de la OMS |
| 💧 **Agua · Los cortes** | Cortes de agua 2024–2026 y su relación con los apagones |
| 🗺️ **Ecuador en datos** | Hallazgos del análisis y buscador de cantón con los días de reserva sugeridos |
| 📄 **Plan en PDF** | Plan de luz y plan de agua del hogar, listos para imprimir |

Incluye modo oscuro y claro, animaciones que se pueden pausar, recorrido guiado y diseño adaptable al celular.

## 🚀 Cómo ejecutarlo

```bash
# 1. Crear y activar el entorno
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Abrir la aplicación en http://127.0.0.1:5000
python app.py
```

### 📓 Notebook de análisis

Abre `notebooks/analisis_cortes_luz_agua.ipynb` en VS Code (extensión **Jupyter**) y elige el kernel del entorno `.venv`;
luego **Run All**. También funciona con Jupyter Notebook:

```bash
pip install notebook
jupyter notebook notebooks/analisis_cortes_luz_agua.ipynb
```

### ⚙️ Scripts del pipeline

```bash
python -m analisis.limpieza      # vuelve a limpiar los datos crudos
python -m analisis.exploracion   # vuelve a generar las figuras
python -m pytest -q              # ejecuta las 50 pruebas
```

> Las tablas limpias y las figuras ya están en el repositorio; si se borran, la aplicación las vuelve a generar.

## 🛠️ Herramientas implementadas

- **Lenguaje:** Python 3.10+
- **Análisis de datos:** `pandas`, `numpy`
- **Visualización:** `matplotlib` (figuras del análisis) y gráficos SVG propios en la aplicación
- **Aplicación web:** `Flask` (API en JSON), HTML, CSS y JavaScript
- **Reportes:** `reportlab` (planes del hogar en PDF)
- **Pruebas:** `pytest` (50 pruebas automáticas)
- **Lectura de Excel:** `openpyxl`
- **Otras herramientas:** Jupyter Notebook / VS Code, Git + GitHub

## 🗂️ Estructura del repositorio

```
📦 WattPlan
├── 🐍 app.py                     Servidor Flask: página, API JSON y PDF
├── 📋 requirements.txt           Dependencias
├── 📖 README.md
│
├── 📓 notebooks/
│   └── 📒 analisis_cortes_luz_agua.ipynb   Análisis paso a paso
│
├── 🧪 analisis/                  Pipeline de datos
│   ├── 🧹 limpieza.py            Datos crudos → tablas limpias
│   └── 📊 exploracion.py         Estadística y figuras
│
├── 🔌 api/                       Conecta el núcleo con la web
│   ├── ⚙️ servicios.py           Luz y agua
│   ├── 🗺️ ecuador.py             Ecuador en datos y ficha por cantón
│   └── 📄 pdf.py                 Planes del hogar en PDF
│
├── 🧠 wattplan_core/             Núcleo en Python puro
│   ├── 🧱 modelos.py             Clases y clausura
│   ├── 🔢 algoritmos.py          Ordenamiento, búsqueda binaria y mochila
│   ├── 🔋 calculos.py            Batería, inversor, generador y costos
│   ├── 🎯 optimizador.py         Qué conectar con batería limitada
│   ├── ⏱️ simulacion.py          Carga de la batería durante el corte
│   ├── 💧 agua.py                Reserva de agua por persona y días
│   ├── 📈 analisis.py            Cortes de luz y encuesta con pandas
│   ├── 📥 datos.py               Carga de tablas
│   └── 📝 reporte.py             Reporte del hogar
│
├── 🗄️ datos/
│   ├── 📥 crudos/                Archivos originales (no se editan)
│   │   └── 🏛️ cenace/            Informes del CENACE (PDF y Excel)
│   ├── 🧹 limpios/               16 tablas estandarizadas + bitácora
│   └── 📌 app/                   Tablas de referencia de la aplicación
│
├── 📊 resultados/
│   ├── 🖼️ figuras/               12 gráficos del análisis
│   └── 🧾 resumen.json           Cifras clave
│
├── 🎨 static/                    Estilos y JavaScript de la interfaz
├── 🧩 templates/                 Página principal
├── 🖌️ assets/                    Logo e íconos
├── ✅ tests/                     Pruebas automáticas
└── 📝 docs/                      Informe, fuentes y guiones
```

## 📏 Reglas de los datos

- 🔤 Columnas en `minusculas_con_guion_bajo`, con la unidad en el nombre (`_mwh`, `_pct`, `_horas`).
- 📅 Fechas en formato `AAAA-MM-DD`.
- 🔒 Los archivos de `datos/crudos/` no se modifican: cada corrección queda en el código y en la bitácora.
- 🔗 Cada fila conserva su fuente y se marca si es oficial, de prensa o una estimación propia.
- ⚠️ Las cifras de prensa que no pudimos confirmar quedan con `verificado = False`.

## 🏛️ Fuentes principales

CENACE (Rendición de Cuentas 2024 y 2025) · ARCONEL (balance de energía 2025 y pliego tarifario) ·
INEC (Censo 2022 y estadística de agua potable 2024) · Banco Central del Ecuador · OMS / OPS / ONU · RTE INEN 035 y PLANEE.
Detalle y enlaces en [`docs/FUENTES.md`](docs/FUENTES.md).

## ⚠️ Limitaciones

- La curva por hora del CENACE corresponde a un día de seguimiento del plan de cortes; sus valores se leyeron del gráfico.
- La utilidad de cada aparato en la mochila es una ponderación propia, no un dato oficial.
- Los litros por persona son normas generales; el consumo real cambia con el clima y las costumbres.
- La planilla estimada incluye energía y comercialización, no alumbrado público ni tasas municipales.

## 👥 Equipo

| Integrante |
|---|
| Adrián Montoya |
| María José Samaniego |
| Fernando Oliva |
| Alexander Colta Anrango |
| César Vallejo |

## 🌱 Impacto del proyecto

Este proyecto permite que los hogares ecuatorianos dejen de improvisar ante los cortes de luz y de agua y tomen
decisiones respaldadas en datos oficiales. Al saber qué batería o generador necesitan, qué aparatos conectar primero
y cuánta agua guardar según su cantón, las familias protegen lo esencial: equipos médicos, estudio, trabajo desde casa,
alimentos e higiene.

- **Social:** reduce el riesgo de quedarse sin luz ni agua, sobre todo en los cantones con menos acceso a la red pública.
- **Económico:** evita comprar equipos de respaldo más grandes de lo necesario y muestra cuánto cuesta cada aparato en la planilla.
- **Ambiental:** promueve el ahorro de energía y de agua, y advierte sobre el uso seguro de generadores.
- **Transparencia:** reúne en un solo lugar datos públicos que hoy están dispersos, cada uno con su fuente verificable.

<div align="center">

**Samsung Innovation Campus · 2026**

</div>
