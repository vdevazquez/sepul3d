# Ensayos del cuaderno del Fuero

14 de diciembre de 2026. [Cuaderno](../../Arte/Coloma/Cuaderno.html) · [Lector](../../Arte/Coloma/Manuscrito/Lector.html) · [Alcance histórico](../../Arte/Coloma/LEEME.md)

## Resultados

### Reglas y guardado

[Lectura.json](Lectura.json) registra **130 secuencias terminadas y 2246 acciones comprobadas**, con serialización y restauración en cada paso. Se leyeron los nueve archivos de prueba de Los dos sacos y la [décima copia independiente](../Mision/Jugador/Alba_reparada.json). Los seis primeros permanecen abiertos y el cuaderno exige una resolución antes de heredar el resultado. Las copias 07 a 09 ofrecen desenlaces listos. Se prepararon dos variantes adicionales ejecutando acciones del motor de la misión en copias en memoria.

| Entrada | Estado al importar | Hogazas / personas en la fila | Secuencias terminadas |
| --- | --- | ---: | ---: |
| 07 | Queja pública con testimonio de Sancha | 14 / 1 | 20 |
| 08 | Pacto con Sol | 12 / 2 | 30 |
| 09 | Silencio, sin devolución | 3 / 7 | 30 |
| 02 + ambas cuentas y queja ante Lope | Confesión de Martín, sin exponer a Sancha | 14 / 1 | 20 |
| 09 + compromiso con Martín, devolución de los dos sacos y avance de 1440 minutos | Recuperación parcial de la hornada en el día 3 | 8 / 4 | 30 |

Se probaron conservar o vender la hoja, leer o pedir lectura, continuar sola o con quienes estaban disponibles, dejar el aviso a Lope, Sol o al comprador cuando lo había. Se forzaron las respuestas erróneas antes de corregirlas. Se comprobaron la identidad de la persona que entrega y de quien compra, las limitaciones de Martín tras la queja y el favor debido a Sancha tras perder un cliente. Otras pruebas cubren una promesa de transporte aceptada, puesto cerrado, primer saco entregado, préstamo de la hoja, devolución sin fecha en una partida antigua, adelanto cobrado, revisión caducada y saltos imposibles en la secuencia.

La décima copia procede de una descarga tardía jugada en Chromium con el plano 2. Se comparó su resumen de trece campos con el de la variante calculada a partir de 09. Coinciden todos, por lo que la misma secuencia de hechos se cuenta una sola vez en la tabla.

Estas cantidades miden variantes de una prueba de texto. No equivalen a trayectos recorridos en el mundo. En la tabla se consigna el reparto visible a la hora de cada caso. Un puesto cerrado se identifica como tal en la interfaz.

Las firmas de los diez archivos y las del campo `s` se conservan por separado. El guion comprueba que las partidas leídas no cambian durante su ejecución. El control de integridad posterior avisa si ha cambiado únicamente el resto del archivo y falla si cambia el estado de la misión. Las coordenadas, la cámara y el motor de marcha se comprueban en sus propios ensayos.

### Interfaz en navegador

* [Cuaderno.json](Cuaderno.json) reúne catorce comprobaciones de Chromium 156.0.8078.79, en ventana de 1440 × 950 y emulación de ventana móvil de 375 × 740. Se hicieron clics reales en los ocho hitos, controles de mapa, acciones, lector y menús. Se guardó y restauró una copia tras vender la hoja, se rechazó una partida sin desenlace, se importó la 08 y se probó un archivo incompatible. Se recargó el navegador desde una consulta importada y tras un cambio de perfil. Se simuló una copia local dañada. Las capas descargadas fueron idénticas byte por byte a sus originales distribuidos.
* La entrada **Cargar partida I** se usó también con las diez copias individuales. Las seis pendientes conservaron el ejercicio anterior y sus registros locales. Para las cuatro albas se verificaron los trece campos heredados, la compañía disponible, el puesto y la recuperación tras una decisión y una recarga. En la [devolución tardía](Reparada.png) se completó la consulta y se avisó a Lope. Al reabrir quedaban ocho hogazas, cuatro personas en la fila y un viaje pendiente. Una copia sin fecha se importó sin deducirla y una con fecha futura se rechazó.
* [Lector.json](Lector.json) comprueba cuatro concordancias con tres JPEG, zoom, guía, hoja entera, flechas, Inicio y navegación con fragmentos de URL. Se probó el visor independiente a 1366 × 810 y 375 × 720 y dentro de un marco aislado en ventana de 1024 × 640. En el marco llegaron los avisos de selección 98, 49 y 99, por carga, petición del padre y pulsación en el lector. Se comprobó el cierre por botón y Escape.
* Los ensayos de Playwright se lanzaron con Chromium en modo sin conexión. El cuerpo HTML se sirvió desde memoria en una ruta interceptada de 127.0.0.1. No hubo otros accesos de red ni errores de página. Este método verifica que los recursos están dentro de los dos archivos. No comprueba las políticas de almacenamiento de cada navegador para `file://`. La vía de Lope comprueba la respuesta y el subtítulo. La voz depende de las voces españolas instaladas. No se ha certificado su calidad ni se ha probado un teléfono físico.
* [Integridad.json](Integridad.json) documenta la reconstrucción en memoria de los dos HTML, comparación con sus pruebas, las tres proyecciones de nodos, la intersección exacta de los conjuntos de vértices fluviales en el nodo 255618882, los 3 995 000 m² de bandas y la ausencia de capas para cuatro identificaciones sin posición contrastada. Los cálculos de coordenadas no prueban continuidad histórica.

### Foco y mando en el ejercicio

Se comprobó en Chromium a 960 × 540 la misma lectura con ratón, Tab, Intro y Escape antes y después del cambio. [Controles.json](Controles.json) conserva las dos firmas, la secuencia de decisiones y el foco obtenido en cada retorno. La referencia [715fef0f](Antecedente/Cuaderno.json) se reconstruye en memoria con [la plantilla anterior](Antecedente/Plantilla.txt), [su interfaz](Antecedente/Interfaz.txt) y los mismos recursos, comprobando el SHA-256. Se conserva [la lectura anterior](Antecedente/Lectura.json) del plano 7. La versión nueva se probó con los nueve ejemplos del plano 8 y la copia reparada del plano 2.

| Acción objetivo en el mismo recorrido | Tab antes | Tab ahora |
|---|---:|---:|
| Vender el dibujo desde la pestaña del ejercicio | 7 | 2 |
| Identificar la era entre dos caminos tras cerrar el folio | 9 | 2 |
| Seleccionar la unión al volver del mapa | 8 | 3 |
| Avisar a Nuño después de reabrir el cuaderno | 8 | 3 |

Ambas lecturas llegan a idénticas diez decisiones. El foco se quedaba dentro del lector cerrado o sobre la pestaña del ejercicio. Ahora vuelve a la pregunta. Si sólo se consulta el mapa o el folio desde una respuesta enfocada, se recupera esa respuesta. Después de elegir la reserva y volver a abrir el documento, el aviso permanece pendiente hasta la elección de su destinatario.

La segunda prueba simula un mando estándar mediante Gamepad API. Se completaron dos variantes con destinatarios diferentes. Se probó la convivencia con el ratón dentro del facsímil, las flechas y Escape, el zoom y la panorámica del mapa, el cambio de perfil, el registro, la cancelación y la confirmación de reinicio. Mantener A, pulsarlo junto a la cruceta o reconectar con A pulsado dejó intacta la elección siguiente. La [imagen del aviso pendiente](Destino.png) se tomó tras mantener A sobre la decisión anterior. Se abrieron también el folio y el retorno a 375, 960 y 1366 píxeles de ancho. Siguen pendientes las pruebas de mando físico. Los diálogos del sistema de archivos, los enlaces externos y el detalle ampliado del manuscrito requieren ratón o teclado.

### Capturas del navegador

[Mapa y era](Mapa.png) · [Unión de las aguas](Union.png) · [Copia ficticia](Copia.png) · [Pantalla móvil](Movil.png) · [Palomas, 11r](Palomas.png) · [Aro, 20v](Aro.png)

Las capturas de mapa contienen una obra derivada de MDT25 © IGN, CC BY 4.0 scne.es, y una selección © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Las dos imágenes del lector muestran la digitalización de dominio público de la Biblioteca Histórica de Santa Cruz, Universidad de Valladolid, U/Bc Ms 158. [Procedencia de las caras](../../Arte/Coloma/Manuscrito/LEEME.md).

## Repetición

Los comandos parten de `Sepulveda`. Se utilizó Node 24.22.3 con soporte de importación de JSON, Python 3, GDAL 3.10.3, Shapely 2.2.0 para extraer cartografía y Playwright para las comprobaciones del navegador. Se puede definir la variable de entorno `CHROMIUM` con la ruta del ejecutable. Los dos HTML publicados no necesitan esas herramientas.

Control local de los archivos distribuidos sin regenerar las capturas ni alterar partidas.

```sh
node Pruebas/Coloma/lectura.mjs
python -B Pruebas/Coloma/verificar.py
```

Para regenerar la entrega del cuaderno y sus resultados después de modificar sus fuentes o las reglas importadas, seguir este orden. Los comandos vuelven a escribir únicamente los productos de Coloma.

```sh
python -B Arte/Coloma/Manuscrito/publicar.py
node Pruebas/Coloma/lectura.mjs --guardar
python -B Arte/Coloma/compilar.py
python -B Pruebas/Coloma/lector.py
python -B Pruebas/Coloma/cuaderno.py
python -B Pruebas/Coloma/controles.py
python -B Pruebas/Coloma/verificar.py --guardar
python -B Pruebas/Coloma/verificar.py
```

Opcionalmente, antes de compilar el cuaderno, `python -B Arte/Coloma/cartografia.py` vuelve a extraer las bandas del MDT25 incluido en la base original. El argumento opcional `/ruta/casco.osm` exige el XML exacto del 13 de diciembre, con SHA-256 `cc15782c88add36ee73e74211e59e4269bfffb3108ecb0493759daf2ca75dd9c`. La API pública sirve cartografía viva. La respuesta bruta con metadatos de editores se omite. Se suministra el [extracto procesado de cauces y topónimos](../../Arte/Coloma/Agua_OSM.json) con identificación y versión de las entidades. La regeneración del cuaderno utiliza ese extracto y los JPEG completos y se puede realizar sin consultar los servicios externos.
