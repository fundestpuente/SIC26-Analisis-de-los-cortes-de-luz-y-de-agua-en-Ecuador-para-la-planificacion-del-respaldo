# Informe de análisis de datos

**Proyecto:** Análisis de los cortes de luz y de agua en Ecuador para la planificación del respaldo energético e hídrico de los hogares
Samsung Innovation Campus · Aula EC-B

Este informe resume cómo pasamos de los archivos que reunió el equipo a los resultados que usa la aplicación.
Todas las cifras se pueden regenerar con `python -m analisis.limpieza` y `python -m analisis.exploracion`.

---

## 1. Datos recolectados

| Archivo crudo | Quién lo trajo | Fuente | Contenido |
|---|---|---|---|
| `cenace/cenace_2024.xlsx` + PDF | Fernando | CENACE, Rendición de Cuentas 2024 | Plan de cortes por distribuidora, carga desconectada por hora, generación que ingresó por el estiaje |
| `cenace/cenace_2025.xlsx` + PDF | Fernando | CENACE, Rendición de Cuentas 2025 | Horas de desconexión por distribuidora, demanda mensual, importaciones |
| `balance_energia_2025.csv` | Adrián | ARCONEL | Balance mensual de energía de las 20 distribuidoras (240 filas × 36 columnas) |
| `cortes_referencia.csv` | Fernando y César | BCE, SNGR, INEC, EPMAPS, prensa | Eventos de corte de luz y agua, racionamiento cantonal y continuidad regional del agua |
| `cantones_agua.csv` | María José | INEC, Censo 2022 | Hogares y % con agua por red pública en 221 cantones |
| `electrodomesticos.csv` | Alexander | RTE INEN 035, PLANEE, ARCONEL | Potencia, horas de uso y aptitud para batería de 20 aparatos |
| `equipos_respaldo.csv` | Alexander | Fichas técnicas | 5 baterías y 3 generadores |
| `tarifas_arconel.csv` | Alexander | ARCONEL, pliego tarifario | Bloques residenciales, tarifa de la dignidad, incentivo PEC |

En total: **8 archivos, 824 filas crudas**.

## 2. Limpieza

La bitácora completa está en `datos/limpios/reporte_limpieza.csv`. Los problemas más importantes:

| Problema encontrado | Cómo se resolvió |
|---|---|
| Nombres de empresas escritos de tres formas («CNEL-Sto. Domingo», «CNEL EP SANTO DOMINGO», «CNEL EP - STO DOMINGO») | Función `normalizar_empresa()` con un diccionario de equivalencias |
| 36 columnas con nombres largos, tildes y espacios | Se conservaron 17 y se renombraron a snake_case |
| Notas con saltos de línea dentro de las celdas | Unidas en una sola línea |
| 2 fechas de demanda máxima con el año equivocado (2024 y 2026 en datos de 2025) | Marcadas con `fecha_inconsistente` y vaciadas |
| Filas «TOTAL» vacías y porcentajes sin calcular en los Excel del CENACE | Quitadas; los totales y porcentajes se calculan |
| Demanda mensual en 12 columnas (formato ancho) | Convertida a formato largo con `melt` |
| Horas de racionamiento de agua escritas dentro de un texto | Extraídas con una expresión regular (`str.extract`) |
| Un archivo con cuatro tipos de datos mezclados | Separado en cuatro tablas: eventos de luz, eventos de agua, racionamiento cantonal y continuidad regional |
| En 2026 la columna «población afectada» era la población del cantón | Renombrada a `poblacion_canton` |
| Costos de aparatos sin método claro | Recalculados con el bloque de ARCONEL de 101–150 kWh (0,095 USD/kWh) |
| Cifras de prensa de 2026 sin confirmar y estimaciones propias | Marcadas con `tipo_fuente` y `verificado` |

### Validación

| Prueba | Resultado |
|---|---|
| ARCONEL (energía recibida) frente a CENACE (demanda) por empresa y mes | 220 de 228 coinciden (±0,01 GWh); la mayor diferencia es 2,8 GWh |
| Acceso al agua nacional calculado con los 221 cantones | 84,1 % frente al 84,2 % que publica el INEC |
| Suma de la demanda 2025 | 32.650,62 GWh frente a 32.650,66 GWh del informe |
| Suma de energía no suministrada del día de seguimiento | 27.482,41 MWh frente a 27.482,42 MWh del informe |
| Horas sin agua recalculadas (720 − horas × días) | 25 de 25 coinciden con el archivo |

Resultado: **16 tablas limpias** en `datos/limpios/`.

## 3. Hallazgos · Objetivo 1 (luz)

**P1. ¿Cuántas horas al día se cortó la luz en 2024?**
Los cortes empezaron con 2 horas diarias en marzo y llegaron a **14 horas el 25 de octubre**; terminaron el 20 de diciembre.

![](../resultados/figuras/01_horas_corte_2024.png)

**P2. ¿A qué hora se desconectaba más carga?**
Entre las **16h y las 18h**. En el día de seguimiento, la carga cortada por la tarde (13h–19h) fue **2 veces** la de la madrugada.
*Aplicación:* el plan del hogar pregunta la hora del corte y recomienda cargar la batería antes de la tarde.

![](../resultados/figuras/02_curva_horaria_cortes.png)

**P3. ¿Qué distribuidoras son más frágiles?**
El país pierde el **15,9 %** de la energía en distribución; en **CNEL Manabí la pérdida es del 30,5 %** y cinco distribuidoras
de la Costa superan el 20 %. CNEL Guayas Los Ríos tuvo **492 de las 1.484 horas** de desconexión por mantenimiento de 2025.

![](../resultados/figuras/04_perdidas_distribuidoras_2025.png)
![](../resultados/figuras/03_horas_desconexion_2025.png)

**P4. ¿Cuánto consume cada aparato y cuánto dura cada batería?**
El aire acondicionado (198 kWh/mes) y la refrigeradora (108 kWh/mes) dominan la factura. Una batería de 1.024 Wh mantiene el
*kit básico* (router, 3 focos LED y cargadores, 62 W) unas **13 horas**, pero con la refrigeradora baja a **4 horas**.
Con esa batería y un corte de 8 horas, la **programación dinámica obtiene 352 puntos de utilidad y el algoritmo voraz 347**.

![](../resultados/figuras/06_consumo_aparatos.png)
![](../resultados/figuras/07_autonomia_respaldo.png)

## 4. Hallazgos · Objetivo 2 (agua)

**P5. ¿Dónde hay menos acceso al agua por red pública?**
El promedio nacional ponderado es **84,1 %**, pero hay **28 cantones por debajo del 50 %** y 825.852 hogares sin red.
Las provincias con menos acceso son Orellana (57 %), Manabí (61 %) y Esmeraldas (63 %). El cantón con menos acceso es
**Olmedo, Manabí (19 %)**. Entre cantones, la media es 74,9 % y la mediana 78,2 %; el tamaño del cantón casi no explica el
acceso (correlación 0,03).

![](../resultados/figuras/08_acceso_agua_provincias.png)
![](../resultados/figuras/09_cantones_menor_acceso.png)
![](../resultados/figuras/10_distribucion_cantones.png)

**P6. ¿Dónde hubo racionamiento de agua en 2024?**
En **25 cantones** con 1,1 millones de habitantes. En el cantón típico faltaba el agua 552 de las 720 horas del mes; los
casos más graves están en Manabí y Guayas.

![](../resultados/figuras/11_racionamiento_agua_2024.png)

**P7. ¿Cuántas horas al día falta el agua?**
En las zonas urbanas de Galápagos, 15,3 horas al día; en la Costa, 3,8 horas.

![](../resultados/figuras/12_continuidad_regiones.png)

## 5. De los hallazgos a la aplicación

| Hallazgo | Cómo lo usa WattPlan |
|---|---|
| Los cortes llegaron a 14 h/día | Duraciones del plan: 4 h, 8 h, 14 h u otra |
| Más cortes por la tarde | Pide la hora del corte y simula la batería hora por hora |
| La refrigeradora consume casi la mitad de la batería | Optimizador (mochila) que elige qué conectar |
| Acceso y racionamiento distintos por cantón | Buscador de cantón con días de reserva sugeridos (2, 3 o 5) |
| Niveles OMS de 15 a 100 L | Calculadora de reserva por persona y días |

## 6. Limitaciones

- La curva por hora corresponde a un día de seguimiento y sus valores se leyeron del gráfico del CENACE.
- Los puntos de utilidad de los aparatos son una decisión del equipo.
- La autonomía de los generadores depende del combustible; por eso solo se compararon baterías.
- Los datos de racionamiento de agua son los que reportó cada municipio al INEC.
