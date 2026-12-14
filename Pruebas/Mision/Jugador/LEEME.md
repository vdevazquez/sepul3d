# Los dos sacos en el navegador

## Cómo ver la mañana de la devolución

Abre el juego y conserva una copia de tu partida con **H → Guardar copia manual** antes de importar. Elige **H → Importar JSON** y abre [Alba_reparada.json](Alba_reparada.json). La importación sustituye el autoguardado. Pulsa **J** para leer el diario de Elvira. Cierra con **Esc** y pulsa **E** junto al puesto para escuchar a Inés.

Es el día 3. Elvira calló, se comprometió a hacer un viaje para Sol y devolvió el trigo cuando Inés ya había cerrado. La segunda descarga quedó registrada en el día 2. El puesto ha recuperado parte de la hornada. Elvira aún debe el viaje y ya perdió el adelanto. La copia adjunta procede del botón de exportación del juego.

| [Versión F antes del ajuste](F/03_Alba_tardia.jpg) | [Versión I tras el ajuste](03_Alba_tardia.jpg) |
|---|---|
| ![Inés aún ofrece tres hogazas](F/03_Alba_tardia.jpg) | ![Inés ofrece ocho hogazas tras la devolución](03_Alba_tardia.jpg) |
| 3 hogazas, 7 en la fila, 08:30–11:00 | 8 hogazas, 4 en la fila, 07:30–14:00 |

El diálogo ocupa parte de la escena. El guion cuenta también las hogazas y las personas activas en el árbol de Three.js. La copia se identifica mediante la huella SHA-256 de `guardado.exportado` en [Resultados.json](Resultados.json).

La comparación con el [registro anterior](F/Resultados.json) confirma que coinciden las 271 elecciones, los trayectos y los resultados de la vía pública y privada. En el resumen del día 3 del viaje tardío cambiaron únicamente el pan, la fila y el horario. Cambiaron también los parlamentos y el cuaderno para reflejar esa mañana.

## Qué se probó

En la versión I se seleccionaron **271 opciones de misión y las 38 acciones distintas** del catálogo. En cada elección se comprobó que la opción estaba habilitada y visible, que el historial recogía la acción y su destinatario y que la nueva revisión quedaba en el autoguardado. Hubo 30 selecciones adicionales para distinguir interlocutores cercanos. El navegador no notificó excepciones de página durante el ensayo.

| Caso | Resultado |
|---|---|
| Pruebas ante Lope | En los 24 órdenes de cuenta de salida, recepción, marca y declaración de Sancha se comprobó el menú antes de cada pista. La queja estuvo ausente en las 96 consultas incompletas y disponible en las 24 completas. No hizo falta confesión. Se alternaron permiso e intrusión y la lectura propia o por un vecino. Los seis órdenes para reunir las tres ovejas quedaron repartidos entre esas partidas. [Menú de queja](06_Queja.jpg). |
| Pacto privado | Con la marca, el permiso y la confesión se pudo firmar antes de recibir la cuenta del molino. Callar dejó de estar disponible. Al recuperar una mula cargada se volvió junto al animal y se mantuvo su posición. El viaje con Sol se pudo confirmar una sola vez. |
| Horarios y memoria | Lope presenció la intrusión. A las 09:15 Domingo aún la ignoraba. A las 09:29 recordó quién se la había contado. A las 21:00 nadie atendía, pero se pudieron leer la tablilla y la cuenta y consultar el relato del molino. Se comprobaron los turnos desde las 05:59 hasta las 08:00 siguientes. Inés recordó la consulta nocturna y Lope distinguió el aro de la deuda. [Rumor](05_Rumor.jpg). |
| Controles y lectura | Se verificó el avance con W, el inicio por mapa y la cancelación, la cámara con V, la interfaz con U, el ramal con R y el cambio E → F → E. Las opciones se escogieron por número, clic o flechas e Intro. Al 150 % el panel se desplazó para mostrar el último botón al recibir el foco. [Texto ampliado](04_Texto_ampliado.jpg). |
| Guardado | Las nueve copias de [Legado](Legado/) se abrieron con la misión íntegra. La versión I registró `plano: 2` sin desplazar a Elvira ni a la mula en esos casos. **E** abrió el menú previsto en cada copia. Se verificaron también la copia manual, la restauración tras empezar de nuevo y la exportación e importación íntegra. Un archivo con una ubicación de saco inválida fue rechazado sin afectar a la sesión ni al autoguardado. |
| Arranque normal | Tras retirar el parámetro de ensayo se abrió la página y se recargó una vez. En las dos ocasiones se comprobaron el diario, el diálogo y los datos de misión del autoguardado, salvo el minuto porque el reloj ya corría. |

**Detalle de uso detectado en I.** Al guardar por primera vez, la opción de recuperar la copia manual se muestra al cerrar y volver a abrir **H**. Se verificó que el archivo local ya existía antes de cerrar.

## Un viaje completo después del silencio

1. Desde una partida nueva, Elvira decide callar en **T**. El día 2 visita a Martín y se compromete a devolver el trigo.
2. En el [corral](01_Corral.jpg) pide ayuda, cancela la primera carga con **Esc** y comprueba que tampoco ha cambiado el autoguardado. Vuelve a cargar el saco derecho, termina con **E** y deja que se complete la animación del izquierdo.
3. Regresa al Trigo con ambos sacos. A las 10:28 Inés conserva tres hogazas y siete personas esperan. Al cerrar a las 11:00 desaparecen el pan, la fila y la lectura en voz alta. El [puesto cerrado](02_Puesto_cerrado.jpg) admite las dos entregas. Se descargan primero el saco derecho y después el izquierdo.
4. Tras descansar hasta las nueve, la versión F seguía mostrando la escasez del día anterior. En la versión I se comprueba la recuperación parcial desde la primera mañana posterior a la última descarga. Siguen vigentes el silencio, la cancelación del adelanto y la deuda con Sol.

Elvira recorrió seis tramos continuos con su controlador y las colisiones del juego. En total fueron **292,68 m en planta**, de los cuales **138,52 m** con la mula cargada. La marcha acumuló **188,17 s** de simulación. Aparte se esperaron 67,20 s hasta el cierre y se dejaron terminar dos animaciones de 441 y 444 pasos. El descanso avanza el calendario. La lectura de las opciones no está cronometrada.

La prueba lógica independiente [Reparacion.json](Reparacion.json) cubre los dos órdenes de entrega, 0, 1 o 6 noches entre sacos y cuatro momentos de la descarga final, incluido el último segundo del día. Se consultaron 2.418 menús, se realizaron 74 relecturas y se rechazaron 12 estados incoherentes. Las comprobaciones incluyen las siete voces, los límites del horario y siete mañanas sucesivas. Si una copia antigua ya contiene las dos entregas y falta la fecha, el diario lo indica y conserva el último estado conocido. Si queda un saco por devolver, la próxima descarga fija la fecha.

## Cómo repetir

Desde el directorio de `Sepulveda.uproject`, [cotejar.py](cotejar.py) comprueba los dos registros archivados y las huellas de las partidas con Python 3.11 o posterior. Se puede ejecutar sin el navegador ni el HTML de la versión anterior.

```sh
python Pruebas/Mision/Jugador/cotejar.py
```

Para repetir los ensayos con los archivos actuales hacen falta además Node.js 24, Playwright para Python, Chromium y Mesa.

```sh
node Pruebas/Mision/Jugador/reparacion.mjs
MESA=1 python Pruebas/Mision/Jugador/jugador.py
```

Para aislar el viaje y los guardados se puede ejecutar solo este grupo.

```sh
MESA=1 python Pruebas/Mision/Jugador/jugador.py --casos tardia,copias,recargar
```

El guion copia temporalmente `PrototipoWeb/Jugar.html`. La opción `--juego` permite elegir otra compilación. Se usa una sesión de navegador aislada y el auxiliar [browser.py](../../browser.py) sirve el HTML desde memoria. Con `--guardar` se sustituyen el informe y las capturas correspondientes, también en una ejecución parcial. La copia exportada de la sesión de referencia se mantiene aparte. Los informes identifican el HTML medido por su SHA-256 completo, de manera que se puede distinguir la versión probada de una compilación posterior.

Se usó Chromium 156.0.8078.79 con ANGLE y Mesa llvmpipe, LLVM 19.1.7 de 256 bits. La ventana fue de 860 × 520 con el renderizado al 45 %, 387 × 234 píxeles internos, sombras y sonido desactivados. La versión I tenía 28 modelos y el filtro de visibilidad inicial activo. La anterior tenía 26 modelos. Las capturas son de la interfaz real a esa resolución reducida.

En el modo de ensayo [jugador.py](jugador.py) utiliza eventos de teclado y ratón de Playwright. [recorrer.js](recorrer.js) avanza la simulación a 60 pasos por segundo. Para abreviar las variantes de investigación se lleva a Elvira a posiciones extraídas de los [recorridos](../recorridos.json). El menú y la proximidad los resuelve el juego. El viaje tardío se hizo sin recolocar a Elvira, mediante marcha asistida en el eje y enlaces cortos. La mula vacía se llamó desde el menú. La comparación de una partida sin fecha se hizo retirando esos campos en una copia de prueba antes de importarla.

Estas pruebas miden las opciones, los turnos, la coherencia de los datos y la navegación asistida. Quedan fuera el rendimiento por fotograma, la comprensión de las pistas por jugadores sin guion, la validación con mando físico y la accesibilidad con lectores de pantalla. El consumo del pan y la ejecución del viaje posterior a la deuda continúan pendientes.
