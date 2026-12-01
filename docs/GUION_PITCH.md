# Guion del pitch (7 a 8 minutos)

Cada diapositiva indica quién habla. El texto también está en las notas del orador del PowerPoint.

| Integrante | Diapositivas | Tiempo aprox. |
|---|---|---|
| Adrián Montoya | 1–4, 7, 17–19 | 2:30 |
| Fernando Oliva | 5, 10, 11 | 1:30 |
| María José Samaniego | 6, 12, 13 | 1:30 |
| César Vallejo | 8, 9 | 1:00 |
| Alexander Colta Anrango | 14, 15 (demo), 16 | 1:30 |

**1. Portada**  
ADRIÁN: Buenos días. Somos un equipo del aula EC-B de Samsung Innovation Campus. En los próximos minutos les mostramos un problema que todos vivimos y la herramienta que construimos en Python para enfrentarlo.

**2. Nombre del proyecto**  
ADRIÁN: Nuestro proyecto se llama «Análisis de los cortes de luz y de agua en Ecuador para la planificación del respaldo energético e hídrico de los hogares». La aplicación que lo pone en manos de las familias se llama WattPlan.

**3. Contenido**  
ADRIÁN: Vamos en tres partes: el problema, lo que encontramos en los datos y la solución que construimos.

**4. Cinco integrantes, un repositorio: todos programamos**  
ADRIÁN: Nos repartimos el trabajo por fuentes de datos y por partes del código. Fernando investigó los cortes de luz, María José el acceso al agua, Alexander el consumo de los aparatos y las tarifas, César las pruebas y el impacto, y yo integré todo en la aplicación.

**5. Hasta 14 horas diarias sin luz en 2024, y los cortes volvieron en 2026**  
FERNANDO: En 2024 vivimos el peor estiaje de la historia. Los cortes empezaron con 2 horas y llegaron a 14 horas diarias el 25 de octubre. Fueron 691 horas sin luz y el Banco Central calcula pérdidas por 1.916 millones de dólares. El racionamiento recién terminó en marzo de 2025, y este 16 de noviembre el Cenace volvió a disponer racionamientos de emergencia. No es un problema del pasado: está pasando ahora.

**6. Cuando se va la luz, también se va el agua**  
MARÍA JOSÉ: Hay un efecto que casi nadie ve: el agua también depende de la luz. Cuando se corta la energía, las bombas se detienen y los barrios altos se quedan sin agua. En Quito, 416 mil personas estuvieron en riesgo. Y el problema de fondo es mayor: según el Censo, 825 mil hogares ni siquiera tienen agua por red pública.

**7. Convertir datos públicos dispersos en un plan para cada hogar**  
ADRIÁN: Nuestro objetivo general es convertir datos públicos que hoy están dispersos en un plan concreto para cada hogar. Tenemos dos objetivos de análisis: uno para la luz y otro para el agua. Y el proyecto toca las cuatro direcciones que nos propuso el curso.

**8. Solo datos reales y verificables: cada cifra tiene su fuente**  
CÉSAR: No inventamos ningún dato. Cada integrante buscó una fuente oficial: los informes del CENACE, el balance de ARCONEL, el Banco Central, el Censo del INEC y las guías de la OMS. Reunimos 8 archivos con 824 filas, y todos quedaron en el repositorio, en la carpeta datos/crudos.

**9. Limpiamos con pandas y comprobamos contra los informes oficiales**  
CÉSAR: Los datos crudos venían con problemas reales: filas de totales vacías, nombres de empresas escritos de tres formas, fechas con el año equivocado y datos metidos dentro de textos. Los limpiamos con pandas, y lo más importante: los comprobamos. Cruzamos ARCONEL con CENACE y 220 de 228 registros coinciden; nuestro cálculo de acceso al agua da 84,1 % y el INEC publica 84,2 %.

**10. La luz se cortaba el doble por la tarde que en la madrugada**  
FERNANDO: Analizamos la curva por hora del CENACE. La carga que se cortaba por la tarde, entre las 4 y las 6, era el doble que la de la madrugada. Por eso la aplicación pregunta a qué hora empieza el corte y recomienda cargar la batería antes de la tarde.

**11. La Costa concentra las pérdidas de energía y las desconexiones**  
FERNANDO: También vimos dónde es más frágil la red. Con el balance de ARCONEL calculamos que el país pierde el 15,9 % de la energía, pero en Manabí la pérdida llega al 30 %. Y según el CENACE, Guayas Los Ríos acumuló 492 horas de desconexión en 2025. La Costa es la más expuesta.

**12. 28 cantones tienen menos de la mitad de hogares con agua por red**  
MARÍA JOSÉ: Con el Censo analizamos los 221 cantones. A nivel nacional el 84 % de hogares tiene agua por red, pero hay 28 cantones por debajo del 50 %. Olmedo, en Manabí, llega apenas al 19 %. Orellana, Manabí y Esmeraldas son las provincias con menos acceso. Esto es equidad: no todos los hogares parten del mismo lugar.

**13. En 25 cantones el agua se racionó durante 2024**  
MARÍA JOSÉ: Los datos municipales del INEC muestran 25 cantones con racionamiento de agua en 2024, donde viven 1,1 millones de personas. En el cantón típico faltaba el agua 552 de las 720 horas del mes. Con esto la app sugiere cuántos días de reserva guardar según tu cantón.

**14. Con la misma batería, elegir bien qué conectar da más horas útiles**  
ALEXANDER: Con las potencias de los aparatos y las fichas de las baterías calculamos cuántas horas dura cada equipo. Una batería de 1 kWh mantiene el kit básico 13 horas, pero si conectas la refrigeradora baja a 4. Por eso usamos el problema de la mochila: la programación dinámica elige qué conectar y logra más utilidad que el algoritmo voraz con la misma batería.

**15. WattPlan: el plan para el próximo corte, en menos de 5 minutos**  
ALEXANDER: Esta es WattPlan. En Luz registras tus aparatos y la app te dice qué batería o generador necesitas y qué conectar primero. En Agua calcula cuántos litros guardar. En «Ecuador en datos» buscas tu cantón. Y al final descargas tu plan en PDF para imprimirlo. [Si hay tiempo: demo en vivo de 1 minuto]

**16. Todo el cálculo ocurre en Python, con métodos vistos en clase**  
ALEXANDER: Por dentro, el proyecto tiene cinco capas. Los datos se limpian con pandas, el análisis usa groupby, pivot_table y matplotlib, el núcleo tiene nuestras clases y algoritmos de ordenamiento, búsqueda binaria y la mochila, Flask entrega los resultados, y 50 pruebas con pytest revisan que todo funcione.

**17. Qué entrega el proyecto y a quién ayuda**  
ADRIÁN: Esta versión analiza los cortes y el acceso al agua, calcula el respaldo y la reserva, y entrega un plan en PDF. No vendemos equipos ni predecimos cortes. El impacto es social, porque protege lo esencial; económico, porque evita gastar de más; y ambiental, porque promueve el ahorro.

**18. Funciona hoy, con costo cero, y puede crecer con nuevos datos**  
ADRIÁN: Es viable porque ya funciona, con datos abiertos y sin costo. Es innovador porque une luz y agua en un solo plan y optimiza las decisiones. Y puede crecer: actualizando los cortes con cada informe, sumando datos de consumo por cliente y llevándolo al celular.

**19. Que ningún hogar improvise el próximo corte**  
ADRIÁN: El próximo corte ya tiene fecha. Con WattPlan, cada familia puede pasar de improvisar a tener un plan en cinco minutos. Gracias, quedamos atentos a sus preguntas.

## Preguntas probables y respuestas cortas

**¿De dónde salen los datos?** De informes oficiales: CENACE (rendición de cuentas 2024 y 2025), ARCONEL (balance y pliego tarifario), INEC (Censo 2022 y agua potable 2024), Banco Central y OMS. Están en `datos/crudos/` y cada fila limpia conserva su fuente.

**¿Cómo saben que los datos están bien?** Los cruzamos: 220 de 228 registros mensuales coinciden entre ARCONEL y CENACE, y nuestro acceso al agua da 84,1 % frente al 84,2 % del INEC.

**¿Por qué programación dinámica y no voraz?** El voraz elige primero lo que más rinde por Wh y no revisa combinaciones; la programación dinámica revisa todas y nunca da menos. Con una batería de 829 Wh útiles logra 352 puntos frente a 347.

**¿Los puntos de utilidad son oficiales?** No. Son una ponderación del equipo (equipo médico 100, router 82…). El usuario puede marcar qué no puede apagarse y la app lo respeta.

**¿Por qué la curva por hora es de un solo día?** Es el ejemplo que publica el CENACE en su informe. La usamos para el patrón (más cortes por la tarde), no para totales.

**¿Qué tan precisos son los cálculos de batería?** Usan la energía útil: capacidad × profundidad de descarga × eficiencia del inversor. Son estimaciones; el plan lo indica.

**¿Cómo crecería?** Actualizando los cortes con cada informe del CENACE, sumando consumo por cliente de CNEL, una versión móvil sin internet y alianzas con municipios.

**¿Cómo trabajaron en equipo?** Cada integrante buscó una fuente oficial, limpió sus datos y programó una parte de la aplicación.
