# Cómo se probó Los dos sacos en el hito 05

La [visita libre y las pruebas del hito 07](Villa.md) tienen su propio registro. Los resultados que siguen corresponden a la [revisión 05](https://github.com/vdevazquez/sepul3d/tree/74e47cbfce227f9ff6b97aae701e9efa92e003ba). Para reproducirlos usa esa revisión del código y de los recursos.

Las capturas de juego y las mediciones de pantalla corresponden al prototipo Three.js. Se enviaron entradas al controlador y a la interfaz en Chromium. Los recorridos guiados sirven para repetir encuadres. Las simulaciones sin imagen cubren órdenes de visita, horarios, errores y persistencia. El control de C++ se ejecutó en Linux sin Unreal. Falta una sesión observada con jugadores y vecinos de Sepúlveda.

## Qué abrir y qué intentar

Descarga [el jugable del hito 05](https://github.com/vdevazquez/sepul3d/blob/74e47cbfce227f9ff6b97aae701e9efa92e003ba/Jugar/Sepulveda.zip), extráelo y abre `Jugar.html`. Se puede empezar andando. Guarda una copia desde H antes de importar una partida de ensayo. La importación sustituye el autoguardado del navegador. Guarda también un JSON en disco si quieres trasladarla a otra carpeta, perfil o equipo.

| Prueba en una partida limpia | Resultado observado y cómo comprobarlo |
|---|---|
| Visitar primero el corral. Leer las dos cuentas. Reunir las tres ovejas y conseguir la declaración de Sancha | Lope admite la queja con la marca, las cuentas y el testimonio sin confesión de Martín. Compara el puesto y la oferta del día siguiente con la partida 07. |
| Prescindir de Sancha. Hacer que Martín confiese y negociar con Sol. Devolver un saco, guardar, recargar y volver por el otro | Se conservan S1 y S2 por separado. Una segunda entrada durante el traslado no duplica la entrega. Cuando se devuelve el último saco queda un viaje pendiente para Sol. La partida 06 permite repetir la última descarga. |
| Intentar acusar al molinero después de ver únicamente la falta del aro | Lope pide pruebas del porte y se puede seguir investigando. Dejar pasar la noche sin firmar cambia el pan, la cola, la hora y la oferta. La reparación posterior conserva lo sucedido. Compara las partidas 09 y 10. |
| Apartar la lona sin permiso dentro o fuera del campo de visión de un vecino | La persona que presenció la entrada puede recordarla. Un tercero necesita un encuentro posterior para conocerla. Hay una prueba de reglas y otra con posiciones y tiempo del mundo. |
| Alejarse del barrio, soltar a la mula, recargar de noche y volver al alba | La investigación sigue abierta. El descanso ofrece recuperar la mula. Se ensaya la ayuda con y sin carga. La escena de la mañana se juega en el mismo mapa. |

El [registro de 16 casos](../Pruebas/Mision/resultado.json) contabiliza 38 acciones cubiertas, 324 transiciones, 134 rechazos, 24 órdenes de visita, 128 combinaciones y 13 recargas. Las [80 partidas generadas](../Pruebas/Mision/secuencias.json) añaden 7.200 acciones y 1.431 recargas. Por sí solas solo alcanzan dos desenlaces. La prueba dirigida incluye los tres y la reparación tardía. El [informe de contacto](../Pruebas/Mision/contacto.json) cubre 178.841 pasos de simulación y 4.711,54 m. Su criterio geométrico es la separación de cuerpos, sin mangas, dedos ni cola.

La [doble partida desde la llegada libre](../Pruebas/Mision/Llegada/LEEME.md) pertenece a la versión de trabajo AO. Con un viaje y dos sacos se caminaron 911,45 m. En dos viajes fueron 1.260,25 m. Con lectura simulada de 230 palabras por minuto las duraciones estimadas son 20 min 16 s y 24 min 55 s. El recorrido largo sube a 25 min 28 s contando también los elementos de interfaz. Se usaron los controles de desplazamiento asistido, con seis o nueve recuperaciones manuales y 18 desenlaces desde seis guardados. No se ha medido cuánto tarda un jugador nuevo.

## Comprobaciones sobre el ZIP distribuido

El [registro del ZIP](../Pruebas/Web/Hito05/prueba.json) contiene las huellas de las 45 mallas y de las tres matrices de terreno y oclusión, además de los resultados de 14 controles. El ejecutor vuelve a leer las huellas de los archivos, comprueba las diez partidas y verifica que el documento descomprimido coincide con la versión usada en las pruebas de navegador.

- [Teclado, ratón, guardado y mando simulado](../Pruebas/Web/mandos.json), [importación de las partidas](../Pruebas/Mision/importacion.json), [llegada libre](../Pruebas/Web/Llegada/H05/prueba.json).
- [Cuaderno](../Pruebas/Web/Diario/H05/prueba.json), [lector del Fuero](../Pruebas/Web/Fuero/H05/registro.json) y [registro de fachadas](../Pruebas/Web/Fachadas/H05/Juego/control.json).
- [90 vistas de control](../Pruebas/Web/VistasH05/control.json), [cinco fotos frente al juego](../Pruebas/Web/Fotografias/H05/control.json) y [rendimiento sin capturas](Rendimiento.md). Para leer imágenes externas al ZIP del juego, restaura los lotes de evidencias.

## Dos recorridos, con y sin colisiones visibles

La primera pareja conserva la entrada de la revisión independiente. La segunda prolonga la sujeción del ramal, gira hacia la fachada del reloj y repite el cruce. Cada prueba arranca a la misma hora y desde el mismo estado. Lo que se alterna es el dibujo de las colisiones. La física sigue activa en todas las pasadas.

| Serie | Con diagnóstico | Imagen normal | Registro |
|---|---|---|---|
| Trigo al Museo | [Pasada 1](../Pruebas/Revision/Final_1/ruta.json) | [Pasada 2](../Pruebas/Revision/Final_2/ruta.json) | 6.447 pasos a 60 Hz. Termina a los 107,45 s, al ritmo de la marcha. |
| Subida y descenso a pie | [Pasada 1](../Pruebas/Revision/Final_1/subida.json) | [Pasada 2](../Pruebas/Revision/Final_2/subida.json) | 8.933 pasos a 60 Hz. La ida acaba a los 80,68 s y la vuelta a los 148,88 s. |
| Segundo control de cámara y ramal | [Con diagnóstico](../Pruebas/Revision/CrucesCol/ruta.json) | [Imagen normal](../Pruebas/Revision/Cruces/ruta.json) | [Distancias de paso](../Pruebas/Web/cruces.json) de Elvira y la mula a cada viandante. |

En la prueba principal hay imágenes de los segundos 0, 15, 30, 45, 60 y 75 y de la llegada. Se parte dentro del Trigo, adelantados respecto al inicio del eje de referencia. La última abscisa es 186,922 m sobre el eje blanco. La distancia de 187,021 m designa la polilínea completa del visor. El centro de paso de ensayo bajo el Azogue se aparta 1,13 m de ella. La puerta original carece de hueco en la extrusión. El modelo propuesto queda sujeto a medición.

En el control adicional se toma el ramal a los 0,92 s. La mula ha dejado atrás al segundo viandante al soltarlo a los 51 s. Elvira lo toma otra vez a los 51,25 s y vuelve a soltarlo a los 53 s. Se detectó un salto visual de 86 cm en el cabo libre al retomar el ramal. Falta resolver ese contacto y validar los giros con la pared pegada al animal. El [estudio del ramal y los límites de presión](../Pruebas/Figuras/Continuidad/Hilo/Flanco/Cordon/LEEME.md) recoge las pruebas de figura.

La [traza de cámara](../Pruebas/Web/traza.json) no registró golpes de Elvira ni de la lente en los dos recorridos de referencia. En la escalera hay solapamientos en planta que se separan al considerar la altura. El [retorno bajo el arco](../Pruebas/Web/retorno.json) prueba 36 combinaciones de peso, frecuencia, dirección y reducción de movimiento. Los resultados miden la física de los cuerpos de ensayo. La [cuarta revisión ciega](../Pruebas/Revision/Indice.md) sigue señalando problemas de lectura, contacto y escalera.

## Geometría y motor nativo

- [Transferencia de cámaras](../Pruebas/Camaras.json). En 15.750 proyecciones de las 90 cámaras de Blender el máximo desplazamiento interno fue 0,065 píxeles y la mayor diferencia de posición 0,047 mm.
- [Ajuste de pavimentos](../Pruebas/Web/firmes.json). 1.209.924 muestras sobre 25 zonas del modelo. La diferencia máxima entre la malla ajustada y el terreno de juego fue 0,017 mm. La precisión frente a una medición de calle es otra cuestión y se trata en [Geometría](Geometria.md).
- [Controles del núcleo nativo](../Pruebas/UE/resultados.txt), [montaje de los lotes](../Pruebas/Ensamblaje.json) y [preparación de editor y mapas](Unreal.md). El cuerpo de PowerShell se comprobó en Linux con rutas que contienen espacios y tildes. La ejecución completa bajo Windows y la apertura del editor quedan pendientes.

## Resultado de la copia limpia del quinto hito

La [verificación de la entrega](../Pruebas/Verificacion_05.json) se ejecutó sobre una exportación de Git sin las carpetas del taller. El restaurador añadió 1.761 ficheros. La segunda pasada comprobó 1.762 entradas sin añadir ni sustituir ficheros. La misma ortofoto está en dos lotes. El repositorio extraído y restaurado ocupa unos 2,9 GB, sin las herramientas instaladas.

- Tras instalar las dependencias bloqueadas de Node desde una caché local se regeneró el documento de 14.023.328 bytes. La comparación byte a byte con el jugable fue idéntica. Se ejecutaron 21 controles de Node, las dos baterías de C++ y 14 comprobaciones de navegador sobre el ZIP.
- Blender 4.3.2 reabrió el [estudio de la villa](../Arte/Geometria/Entrega.json). Al repetir `verificar_montaje.py`, el [registro de rayos y apoyos](../Arte/Geometria/control_montaje.json) coincidió byte a byte con el guardado. SHA-256 `c1b65186b9899088aded674b75a2ab8df94544211f702ce857c4fb11505f5b43`.
- PowerShell 7.4.19 en Linux volvió a comprobar 11 cabeceras de datos, 12 tablas y tres folios, con 26 verificaciones SHA-256. Esto deja pendientes las pruebas en Windows y en el editor de Unreal.

## Cómo repetir las pruebas

En una copia limpia del repositorio, con las versiones descritas en [Entorno](Entorno.md). Solo el primer paso y el control básico usan exclusivamente la biblioteca estándar de Python 3.11 o posterior. El compilador y Chromium se necesitan únicamente para sus pruebas respectivas.

```bash
python Herramientas/restaurar.py --todo
python Herramientas/restaurar.py --todo --verificar
python Pruebas/hito.py
cd PrototipoWeb
npm ci
npm run build
cd ..
python Pruebas/hito.py --logica --nativo --navegador
```

Para las pruebas de navegador instala Playwright para Python, indica la ruta de Chromium en `CHROMIUM` si difiere de `/usr/bin/chromium` y, si quieres repetir las condiciones de este servidor Linux, define `MESA=1`. El ejecutor sirve el HTML autocontenido en memoria y bloquea solicitudes adicionales. Las pruebas sin imagen de JavaScript requieren Node. En Linux las pruebas del núcleo nativo requieren Bash y un compilador de C++20. La opción `--guardar` escribe un informe de verificación local.

```bash
python Pruebas/pase.py Nueva
python Pruebas/pase.py NuevaCol --colisiones
python Pruebas/pase.py NuevaConRamal --cruces
python Pruebas/pase.py NuevaConRamalCol --cruces --colisiones
node Pruebas/cruces.mjs
python Pruebas/sonda.py 85 913,226 881,207 988,274 797,175 645,226
```

Los informes de otras versiones se conservan por su valor comparativo. Al reconstruir con distintas versiones de Node, Zstandard, navegador o herramientas de dibujo pueden cambiar la compresión, los píxeles o las huellas. El ZIP del hito es la referencia para comprobar la entrega sin regenerarla.
