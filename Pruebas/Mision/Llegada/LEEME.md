# Los dos sacos desde la llegada libre

**Resultado de 14 de diciembre de 2026.** Dos partidas completas terminaron con los sacos en el horno y un viaje pendiente para Sol. Desde seis guardados previos al pacto se completaron las dieciocho combinaciones de entrada, hora y desenlace. La vía pública, la privada y el silencio se mantienen al recuperar la partida. Pasado el turno de Lope o Sol se puede descansar sin cerrar el caso.

[La curva](01_La_curva.jpg) · [Tres opciones en el diario](14_Tres_opciones.jpg) · [Dos sacos a la vez](11_Carga.jpg) · [14 hogazas y adelanto](16_Adelanto.jpg) · [3 hogazas y cola](18_Cola.jpg) · [Otra oportunidad con Martín](19_Otra_oportunidad.jpg)

## Qué se jugó

Ambas partidas de la compilación AO parten de `comienzo()`, en X 13,25, Y −45,59, con el plano 7. Los pasos son de 1/60 s. Se ejercitan el controlador de marcha, la cámara, los interlocutores que están físicamente al alcance, el teclado, el selector de contexto, los botones, el diario, la pausa y las animaciones completas. En esta prueba se pidió al controlador caminar por cada eje o por una corta aproximación al interlocutor. Los puntos de destino los fija el guion de prueba. No se escribieron posiciones, inventarios, hechos ni el reloj de la partida. Se dibujaron los fotogramas de control, sin medir FPS.

* [Dos viajes](Aventura.json). Elvira pulsa R en el segundo 8. Se han depositado 12 grupos y hay uno en vuelo. Al recuperar la copia manual cae el decimotercero. Elvira inspecciona el rastro y la cubierta, lee las muescas en la escena del horno, obtiene permiso, comprueba el corral, coteja las cuentas, intenta la acusación equivocada y consulta a Yúsuf. Reúne las tres ovejas, recibe la declaración y la confesión, y elige el pacto. Regresa a pie por la mula, pide ayuda y lleva S1 y S2 en viajes distintos. Hay 33 decisiones y 9 copias manuales recuperadas, entre ellas una con cada saco sobre la mula.
* [Un viaje](UnViaje.json). La mula sigue sola hasta la plaza y deja 34 grupos. La copia del segundo 8 conserva el vuelo del trigo. Inés y Domingo leen en voz alta dentro de la ficción, mediante sus textos de conversación. Elvira obtiene el testimonio de Sancha y la confesión de Martín antes de examinar la marca. Contrasta la falta del aro con la reparación. Firma, toma R junto a la mula y pide ayuda. Carga y descarga S2 antes de S1 en un solo viaje. Hay 29 decisiones y 6 recuperaciones manuales. Después se vuelve a abrir el mismo HTML sin parámetros de prueba en el mismo perfil. El diario ordinario y el autoguardado conservan la revisión 29, el día, la deuda, el trabajo, ambos sacos, los nombres de los lectores, las dos posiciones y el rastro. [Diario al reabrir](13_Al_reabrir.jpg).
* La ayuda no movió a la mula ni a Elvira en ninguno de los dos viajes completos. Las ramas abreviadas de recuperación ensayan la opción explícita de traer a la mula vacía desde lejos. El desplazamiento asistido fue de 112,2313 o 109,4307 m según la entrada. Ese recurso de accesibilidad es una elipsis y queda fuera de las distancias recorridas.

## Tiempo que representa la prueba

| AO | Dos viajes | Un viaje |
|---|---:|---:|
| Distancia de Elvira | 1 260,253 m | 911,447 m |
| Con al menos un saco en carga | 277,701 m | 138,861 m |
| Marcha | 801,100 s | 579,300 s |
| Esperas de la mula o la ronda | 8,000 s | 52,267 s |
| Animaciones de los cuatro traslados | 28,983 s | 28,933 s |
| Lectura simulada contando todos los elementos | 689,467 s | 586,317 s |
| Total con ese cómputo | 25 min 27,55 s | 20 min 46,82 s |
| Lectura simulada contando las palabras | 657,367 s | 555,800 s |
| Total con palabras | 24 min 55,45 s | 20 min 16,30 s |
| Salto del calendario al entregar el segundo saco | Día 1 a las 15.07 hasta día 2 a las 09.00 | Día 1 a las 13.44 hasta día 2 a las 09.00 |

Las dos filas de lectura son hipótesis alternativas sobre los mismos paneles. En la primera se cuenta cada grupo separado por blancos, incluidos los signos aislados y los botones de retorno. La segunda exige que el grupo contenga una letra o una cifra y excluye los dos botones fijos de salida y consulta histórica. En las dos se mantiene el ritmo inicial supuesto de 230 unidades por minuto, se suma un segundo por fragmento y se redondea hacia arriba al paso de 1/60 s. Se relee el diario entero al abrirlo. El controlador recibió los pasos de la primera hipótesis en pausa y se comprobó que ningún dato del mundo cambiara durante ellos. La segunda hipótesis se calculó sobre los textos registrados. Los intervalos de 160 a 300 están en [Lecturas.json](Lecturas.json) y [LecturasUnViaje.json](LecturasUnViaje.json). El recorrido de dos viajes supera los 25 minutos bajo el cómputo completo. Harán falta participantes para estimar comprensión, exploración y tiempos reales de lectura. La grabación de estas pruebas comprende entradas, decisiones y capturas, sin vídeo continuo.

## Qué permiten las recargas

[Controles.json](Controles.json) conserva las entradas de `World`, [Estados](Estados) los seis puntos de prueba y [Recargas.json](Recargas.json) la repetición desde **H → Importar JSON** en Chromium. Se mantuvo la investigación abierta y se esperó físicamente sin pulsar teclas para alcanzar cada control. Son minutos de simulación en calle, excluido el tiempo detenido de los menús. La calle avanza 0,47 minutos del pueblo por segundo.

| Minuto desde el comienzo | Hora de la villa | Accesibilidad observada desde ambas entradas |
|---|---|---|
| 15 | 16.03 | Se puede declarar, firmar o callar. |
| 20 | 18.24 | La marcha directa alcanza a Lope cerca de las 18.54. Hay poco margen hasta las 19.00. El pacto se puede firmar y la entrega se hace a las 19.42 en el puesto cerrado. |
| 25 | 20.45 | Ya se han retirado los siete interlocutores. T permite callar o descansar hasta las 09.00 sin cerrar la investigación. Tras descansar vuelven las dos vías y la resolución llega el tercer día. |

Hay 18 desenlaces y 30 copias manuales verificadas en AO, además de las dos partidas largas. El número de pasos de cada rama coincide con el de su repetición en `World`. La posición final difiere menos de 0,1 mm frente al registro numérico redondeado. Las 28 [pruebas de horarios de descarga](Cierre.json) y las 10 [pruebas de queja y silencio](Desenlaces.json) son unitarias, con avance por la API de misión y sin medir distancias.

## Incidencias y versiones

| Versión ensayada | Evidencia |
|---|---|
| [AN8](AN8/Aventura.json) · 7a88a6ac | La ayuda desplazaba la mula 4,4186 m aunque ya estaba junto a Elvira. Al descargar a las 19.42 [el texto anterior](AN8/Aviso.json) daba por presente a Inés. Dos viajes, 25 min 21,45 s y 24 min 49,35 s según cómputo. |
| [AN10](AN10/Aventura.json) · 8f3a29bb | El auxilio con ramal y paso franco conservó ambas posiciones. La recogida al alba se anunció en futuro, aunque el aviso se dibujaba ya a las nueve del día siguiente. |
| AO · 0193205e | Verificados ambos textos privados en pasado. [Puesto cerrado](08_Puesto_cerrado.jpg) y [alba](08_Entrega_fuera_de_turno.jpg). Las otras dos respuestas se revisaron después. |
| AO1 · 5913b13e | [Pantallas.json](Pantallas.json) conserva el aviso de restitución y el de silencio después de actualizar el tiempo verbal. Se cobró el adelanto público y se comprobó que al callar siguiera disponible la reparación. |

[El registro histórico](../../../Docs/Historia.md) distingue el §98, relativo al molino sin aro que encontró el alcalde, de la restitución del porte. Las horas de venta, el depósito nocturno y los costes de las decisiones pertenecen al guion. La descarga conserva la carga física y la disponibilidad del puesto después del cierre. La comprobación al amanecer respeta la ausencia de Inés la víspera. Se mantuvo la vía de acusación fallida por el aro sin alterar la investigación de los sacos.

**Límite de interfaz en AO1.** A 960 × 540, al abrir J, la primera pulsación de Av Pág dejó el panel en 0 px. La flecha abajo enfocó el primer botón y saltó a 996 px. Con foco, Re Pág volvió a 569 e Inicio a 0. La rueda accedió a las tres opciones en 696 px. El registro se conserva como caso previo para contrastar versiones posteriores.

## Reproducción

Node 24, Python con Playwright, Chromium 156.0.8078.79 en Mesa llvmpipe con un núcleo y resolución de 960 × 540. En los modos de paso fijo se silencia el audio. El navegador abre una copia del HTML mediante la ruta interceptada local de la prueba. La reapertura ordinaria usa el mismo origen. Los directorios AN8 y AN10 preservan informes previos y copias de los controladores de ensayo como texto. Los SHA de cada HTML están en los informes, sin duplicar aquí las compilaciones.

En una copia de trabajo, desde esta carpeta, los siguientes comandos regeneran los productos de la versión suministrada.

```sh
node canon.mjs --guardar
node cierre.mjs --guardar
node desenlaces.mjs --guardar
python -B comprobar.py /ruta/al/Jugar.html
python -B finales.py /ruta/al/Jugar.html
python -B sello.py
```

Para comprobar solo las referencias entre informes, imágenes, guiones y copias locales, ejecutar `python -B sello.py`. El verificador omite las compilaciones históricas de HTML. El ensayo de navegación requiere repetir la observación si cambian el tamaño de pantalla, el teclado configurado o la presentación del diario.
