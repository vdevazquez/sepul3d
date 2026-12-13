# Los dos sacos

**Sepúlveda de hoy. Una historia de 1300.** Guía de juego y comprobaciones del prototipo web. Las últimas secciones revelan la solución.

## Para jugar sin conocer el final

Elvira puede dejar marchar a la mula. En la Plaza del Trigo queda el puesto de Inés. Las cuentas se pueden leer personalmente o por boca de quien las lleva. El diario distingue lo observado de lo oído.

| Lugar | Qué buscar |
|---|---|
| Plaza del Trigo | El grano, la cubierta de la mula, el puesto de Inés y su tablilla. La descarga se hace en el puesto. |
| Plaza de España | Martín junto al carro. Pídele permiso para mirar en el corral o prueba por tu cuenta. Cerca de él espera Sol. |
| Entrada de Barbacana | La cuenta de reparación que conserva Yúsuf. |
| Entorno del Azogue | El corral es un depósito móvil bajo lona. Lope escucha ante la puerta. En el ensayo puede acercarse unos instantes a conversar con Domingo. |
| Junto al Museo de los Fueros | La tablilla de recepción está expuesta. Domingo también cuenta lo que sucedió en el molino. |
| Pie de la Subida El Salvador | Sancha necesita recuperar tres ovejas. Suelta el ramal antes de subir. Puedes reunirlas en cualquier orden. |

El carro de Martín y el depósito del Azogue son dos puntos distintos. La orden sitúa la prenda junto a la puerta. La lona del depósito es mobiliario de ficción.

**El paso del Azogue necesita comprobación.** En la maqueta de referencia, la parte 0591 cierra la ruta al museo. El juego empieza con el paso provisional habilitado en el terreno de ensayo. En M puedes conmutarlo lejos del arco. Este hueco provisional no acredita las dimensiones de la puerta real. La vía privada por la marca y la confesión se puede completar sin cruzarlo.

El horno y el molino se consultan como escenas del relato a través de los testimonios. Al salir vuelves al mismo punto. La cuenta de seis y la pieza retirada se pueden revisar aunque Domingo esté ausente.

## Probar las decisiones en menos de un minuto

En `Jugar.html`, abre **Ajustes** con **H** y guarda una copia manual si quieres conservar tu partida. Al importar se sustituye el autoguardado. Pulsa **Importar JSON** y elige una copia de `Pruebas/Mision/Partidas/`. Las nueve proceden de trayectos físicos simulados. Se orientó la cámara hacia el interlocutor al guardar cada copia. **E** abre la interacción.

| Copia | Qué probar |
|---|---|
| 01 · Antes de la queja | Habla con Lope para presentar el testimonio de Sancha. |
| 02 · Antes del pacto | Habla con Sol y decide si te comprometes. |
| 03 · Tras acusar por el aro | Escucha a Lope, calla o continúa buscando pruebas. |
| 04 · Uno entregado | Regresa al corral del Azogue con la mula. Ya entregaste el primer saco. |
| 05 · Camino del Trigo | Vuelve al puesto llevando el segundo saco. |
| 06 · Última entrega | Entrega el saco que queda y observa el cambio al alba. |
| 07, 08 y 09 · Albas | Compara el mismo puesto tras la queja, el pacto y el silencio. Pregunta por el trabajo y mira la fila. |

El archivo `partidas.json` situado fuera de esa carpeta contiene estados de pruebas unitarias. El importador del juego necesita las copias individuales con posición y cámara.

Durante el movimiento de un saco, pulsa **Esc** para cancelar o **E** para terminar. El registro de su posición cambia una sola vez, al concluir la maniobra. Cerrar la página a mitad del porte conserva el estado anterior en una partida guardada. La cámara de carga es provisional. En **H** se puede desactivar esta animación.

## Soluciones y consecuencias

La falta del aro ya fue observada por Lope. El §98 inspira la separación de asuntos. Domingo decidió parar por su cuenta. La causa de la avería, la deuda, las cuentas y el pleito pertenecen a la ficción. La forma del aro está por determinar.

La atribución de la carga exige las marcas de salida y recepción, la identificación de los sacos y una declaración. Esta fórmula es una regla creada para la misión.

```text
Ocho && Seis && MarcaCorral && (Testigo || Confesion)
```

**Queja pública.** Revisa el depósito, coteja ocho salidas con seis recepciones y consigue que Sancha declare tras reunir las ovejas. También sirve la confesión de Martín. Con los dos sacos aún en el corral y antes de firmar, presenta la queja a Lope. El alcalde los restituye. Inés ofrece a Elvira un porte con adelanto que antes correspondía a Martín. Si declaró, Sancha pierde un comprador en esta versión.

**Pacto privado.** Enseña a Martín la marca del depósito o cuéntale qué vio Sancha. Tras la confesión, firma con Sol. La carga queda libre a cambio de un solo viaje. Lleva la mula al corral, carga los dos sacos y entrégalos en el puesto de Inés. Puedes hacer dos viajes y guardar entre ellos. Para recuperar una mula cargada, Elvira vuelve a su lado. La carga permanece donde estaba. El mozo permite cargar y descargar con paso libre a una distancia de hasta seis metros. La ayuda es una regla de alcance. Su intervención visual queda pendiente.

**Silencio.** Antes de firmar puedes callar ante Lope o desde el descanso. Visita el puesto y observa la cola. Aún puedes hablar con Martín, comprometer un porte y devolver los dos sacos para otra hornada. El adelanto cancelado y la escasez de ese día se conservan.

Una elección de desenlace lleva a las nueve de la mañana siguiente sin mover al personaje de calle. En el acuerdo privado esto ocurre tras la segunda entrega. Descansar sin resolver mantiene abiertas las opciones. Tras una noche de espera hay algo menos de pan y una persona más en la cola. La entrega tardía y la cancelación definitiva se reservan para la decisión explícita de callar.

| Estado del puesto a las 09:00 | Pan disponible | Personas en cola | Horario local | Trabajo |
|---|---:|---:|---|---|
| Inicio | 5 | 3 | 06:00–19:00 | Adelanto prometido si vuelve el trigo |
| Otra mañana sin decidir | 4 | 4 | 06:00–19:00 | Promesa demorada |
| Queja pública | 14 | 1 | 06:00–18:00 | Porte y adelanto cobrable una sola vez |
| Pacto cumplido | 12 | 2 | 07:00–17:00 | Viaje de Elvira para Sol pendiente |
| Silencio | 3 | 7 | 08:30–11:00 | Posibilidad de un porte tardío |

Estas cantidades, tiempos y consecuencias son decisiones de diseño. Miden el estado lógico del puesto. La oferta puede aceptarse o confirmarse. El viaje posterior, la búsqueda de comprador de Sancha y el invierno pertenecen a la continuación.

## Datos y guardado

- `PrototipoWeb/mision.json` contiene las voces, los turnos, las tareas y 38 acciones. La versión para Unreal utiliza una copia del catálogo. La comprobación de abajo corresponde al módulo web.
- `PrototipoWeb/mision.js` separa las reglas del motor. `nueva()` inicia el estado v1. `validar(s)` comprueba la versión e invariantes. `ficha(s,id,ctx)` enumera las opciones. `actuar(s,id,accion,ctx)` valida de nuevo la acción y solo escribe el estado si el resultado es coherente.
- `mundo(s)` devuelve disponibilidad, turnos y consecuencias. `diario(s)` reúne las notas. `avanzar(s,minutos)` usa tiempo del mundo. `contacto(s,a,b)` exige que el motor comunique una conversación entre dos vecinos disponibles.
- `PrototipoWeb/motor.js` mide visibilidad y proximidad, guarda la posición de Elvira y de la mula en el estado del mundo y aplica el movimiento. La carga normal requiere que el animal esté a menos de 4,4 m del punto de intercambio y que haya paso. El auxilio prolonga el alcance si el paso está libre.
- Cada saco tiene identificación propia, `S1` o `S2`, y una ubicación entre `corral`, `mula` y `horno`. Una orden dirigida a un saco ya trasladado se rechaza. Una revisión de menú antigua se puede rechazar mediante `ctx.revision`. Es un juego local para una persona.
- El estado conserva deuda, pacto, confianza, testigos directos, visitas nocturnas y fuente de los rumores. Conocer una intrusión requiere verla o hablar con alguien que lleve al menos quince minutos de juego al corriente. En el recorrido web, Lope y Domingo tienen una ocasión de conversar en la escena de ensayo. Las demás parejas se prueban en la lógica, sin una red completa de rutinas 3D.

## Pruebas que se pueden repetir

Desde el directorio que contiene `Sepulveda.uproject`, con Node.js 24.22.3 en esta ejecución, sin dependencias de navegador para estas pruebas.

```sh
node Pruebas/Mision/comprobar.mjs
node Pruebas/Mision/secuencias.mjs
node Pruebas/Mision/recorrer.mjs
```

Con `--guardar` cada comando vuelve a escribir sus JSON de evidencia en `Pruebas/Mision/`.

| Prueba | Resultado | Evidencia |
|---|---|---|
| Casos de decisión, acceso, reloj y persistencia | 16 superados. 324 acciones válidas, 134 rechazos sin mutación, 13 relecturas JSON. Las 38 acciones del catálogo se ejercitaron. | `resultado.json`, `partidas.json` |
| Visitas y regla de atribución | Incluidas en los 16 casos. Los 24 órdenes de cuatro grupos de pistas y las 128 combinaciones de siete hechos dan el resultado esperado. | `comprobar.mjs` |
| Secuencias generadas con semilla 1300 | 80 partidas de 90 acciones, 7.200 transiciones y 1.431 relecturas correctas. Predomina el silencio por su disponibilidad inmediata. Las rutas deliberadas comprueban por separado cada final. | `secuencias.json` |
| Simulación de marcha, obstáculos y alcance | Tres finales, una investigación ampliada y una colisión de control con la parte 0591. | `recorridos.json` |
| Importación desde la interfaz web | Se recuperaron las nueve copias y coincidió cada estado completo. Se pulsaron las opciones de queja, pacto, silencio y última entrega. | `importacion.json` |

Para repetir la prueba de interfaz, ejecuta `python Pruebas/Mision/importar.py --guardar` con Python, Playwright y Chromium disponibles. El auxiliar `Pruebas/browser.py` sirve el HTML en memoria. Aquí se usó Chromium 156.0.8078.79 a 1280 × 720 con el reloj de simulación detenido para comparar el estado íntegro antes de seguir andando. Se contaron 14, 12 y 3 mallas de hogaza visibles en la escena. La prueba de captura no mide rendimiento.

Las imágenes proceden del juego y muestran el mismo puesto y encuadre. En el pacto se llega a las 09:00 porque Elvira acaba de descargar. En los otros dos casos el reloj marca las 09:40 tras caminar desde el Azogue. En la vista privada un transeúnte pasa muy cerca de la grupa de la mula. Falta ajustar la separación entre personajes.

| [Queja pública](Capturas/07_Alba_publica.jpg) | [Pacto privado](Capturas/08_Alba_privada.jpg) | [Silencio](Capturas/09_Alba_silencio.jpg) |
|---|---|---|
| ![Una persona en la fila de Inés](Capturas/07_Alba_publica.jpg) | ![Dos personas y la mula descargada](Capturas/08_Alba_privada.jpg) | ![Siete personas para tres hogazas](Capturas/09_Alba_silencio.jpg) |

### Marcha e interacción

Cada recorrido usa el mismo controlador `World.step` a 60 pasos de simulación por segundo. El guion sigue el eje y se aproxima a los objetos mediante el mismo sistema de movimiento y colisión. Las acciones pasan por las comprobaciones de alcance y visibilidad. El guion conserva las posiciones al guardar y volver a cargar. No genera imágenes ni mide fotogramas por segundo. Los tiempos se refieren a desplazamientos y esperas simuladas. El guion elige las respuestas de inmediato y no representa el tiempo que necesitará un jugador para leer o explorar.

| Partida | Distancia en planta | Tiempo simulado | Acciones | Condición |
|---|---:|---:|---:|---|
| Privada, sin Sancha | 853,58 m | 9 min 00,47 s | 12 | Maqueta de referencia. Dos viajes y recarga entre sacos. 277,03 m con carga. |
| Pública, sin confesión | 848,20 m | 9 min 03,50 s | 17 | Vano de ensayo. Corral antes de Inés. Regreso desde las ovejas. Incluye la espera del alcalde. |
| Silencio tras acusar por el aro | 335,83 m | 3 min 24,37 s | 4 | Vano de ensayo. Vuelta al puesto al alba. |
| Investigación completa y ronda de la mañana siguiente | 1.657,04 m | 17 min 31,33 s | 30 | Vano de ensayo. Todas las pistas, dos escenas, dos viajes y las voces de los siete vecinos tras la entrega. |
| Control de la referencia | 154,15 m | 1 min 35,42 s | 0 | Colisión esperada al intentar ir al museo por la parte 0591. |

La segunda entrega de la investigación completa ocurre a los 13 min 05,57 s. Los últimos 4 min 25,76 s corresponden a la vuelta por los siete vecinos. La duración objetivo de 15–25 minutos necesita contraste con personas que jueguen por primera vez. Las decisiones rápidas pueden cerrar el asunto mucho antes.

Las posiciones de `recorridos.json` están en metros locales. El origen ETRS89 / UTM 30N es E 437250, N 4572050, cota 900 m. La geometría provisional y las aproximaciones a los personajes no validan el estado actual de accesos, fachadas ni peldaños. La prueba termina la tarea de las ovejas en el primer tramo de la subida. La ida y vuelta por toda la cuesta se evalúa por separado.

## Qué conservar al continuar

La mañana de cada desenlace queda jugable. La deuda no implica que Elvira sea juez. El viaje para Sol sigue pendiente, también cuando se confirma el turno. Una secuela puede consultar la declaración de Sancha, la pérdida del porte de Martín, el encargo de Yúsuf y la confianza de los vecinos. El cobro duplicado por un intermediario se reserva para el capítulo V. Los estados de este prototipo no constituyen una partida importable directamente en Unreal.
