# SEPÚLVEDA · Tomas a paso fijo

**Las películas muestran el juego a tiempo de simulación.** El motor y la cámara avanzan a 60 Hz. La grabación de 12 fotogramas por segundo conserva una imagen cada cinco pasos y un segundo de sonido por cada segundo simulado. La frecuencia elegida para exportar no mide el rendimiento del navegador. La velocidad interactiva requiere una [prueba aparte](../rendimiento.py).

## Piloto de cinco segundos

[Reproducir la prueba del Trigo](Prueba_Ruta.mp4) · [Inicio](Prueba_Ruta_inicio.jpg) · [Centro](Prueba_Ruta_medio.jpg) · [Final](Prueba_Ruta_fin.jpg) · [Datos de la ejecución](Prueba_Ruta.json)

La prueba se grabó sobre una copia de trabajo anterior identificada por la huella SHA-256 `db79d0cee16b2df3a757b4b93d72b2e2d8d1e354a1c6b796110b3834f88bd28b`. La imagen enseña a Elvira tomar el ramal junto al puesto del Trigo. Puede diferir de las versiones posteriores de las fachadas, el terreno y la iluminación.

| Control del piloto | Resultado |
|---|---|
| Paso de simulación | 300 actualizaciones en 5 s |
| Vídeo | 60 JPEG distintos, 960 × 540, salida H.264 a 12 Hz |
| Sincronía | Ambas pistas empiezan en 0 y duran 5,000 s. Los 60 tiempos de presentación corresponden a su fotograma |
| Sonido original | 240.000 muestras por canal, 59 bloques, 11 pisadas de Elvira |
| Nivel eficaz por canal | 0,10475 y 0,09662 antes de comprimir. 0,10428 y 0,09624 después de descodificar AAC |
| Coste de proceso | 348,5 s de captura. 377,7 s en total con Chromium 156 y SwiftShader bajo carga variable |

El control ligero y el piloto coinciden en los instantes de acción, las 11 pisadas y los niveles de señal a siete decimales. **Las huellas digitales de las dos mezclas PCM son diferentes.** La comprobación no permite afirmar identidad muestra a muestra ni atribuir la discrepancia a una causa concreta. Cada informe conserva la huella de su propia ejecución.

## Cómo se obtuvo la imagen

El grabador copia `Jugar.html` y los guiones en un directorio temporal al comienzo de la ejecución. Ambos trayectos usan la misma copia si se solicitan juntos. El registro de cada película incluye su SHA-256. El navegador abre esa copia en modo de prueba `?qa=1` con [browser.py](../browser.py), que sirve el documento en memoria e impide solicitudes adicionales. Espera la carga de todos los modelos y usa [reproducir.js](../reproducir.js) sin alteraciones.

La escena se dibuja en WebGL. Se obtiene el lienzo directamente con `canvas.toDataURL('image/jpeg', 0.915)`. Los botones, nombres y paneles HTML quedan fuera del lienzo. Las imágenes de inicio, centro y final se copian de los JPEG originales. El contador de fotogramas distintos compara sus bytes antes de codificar. La película utiliza H.264, muestreo 4:2:0, matriz BT.709 y sonido AAC estéreo. La compresión de imagen y sonido tiene pérdidas.

| Trayecto | Entradas de control |
|---|---|
| Ruta | Elvira parte del Trigo y la mula entra por el eje. Se toma el ramal en el paso 55 y se suelta en el 2.820. Se gira la vista entre los segundos 48 y 50. Se sigue hasta rebasar la Puerta del Azogue. |
| Subida | Elvira parte a pie de la calle del Conde. Al terminar el ascenso se invierte el sentido de marcha en el mismo mundo y se completa el descenso. El reloj, la cámara y el audio continúan sin cortes. |

La capa de ensayo y el horario solar de las 09:00 se fijan en el guion. Los árboles y vehículos siguen la configuración inicial del juego, registrada en cada JSON. La reproducción muestra el estado provisional de la arquitectura, los personajes y la topografía de la versión capturada. Las [fuentes de la maqueta](../../Docs/Fuentes.md) y el [control de rasante](../../Arte/Precision/LEEME.md) delimitan la precisión disponible. El perfil de la subida aún requiere medir los peldaños en la calle.

## Cómo se obtuvo el sonido

[AudioToma.js](../AudioToma.js) permite que el propio módulo [Sound](../../PrototipoWeb/sonido.js) cree sus nodos sobre un `OfflineAudioContext` estéreo de 48.000 Hz. Mientras se programa el sonido, el contexto indica estado activo y devuelve el tiempo del paso actual. La primera llamada a `tick` usa el instante 0 y cada paso siguiente avanza 1/60 s. El constructor original de `AudioContext` se restituye en cuanto el juego crea sus nodos.

El juego genera el ambiente, las pisadas, los cascos, las campanas y la música según lo que ocurre en la simulación. Una vez programados los pasos se renderiza la mezcla y se transfieren al codificador bloques de hasta 4.096 muestras por canal en coma flotante de 32 bits. Se conserva el nivel del juego. La pista contiene exclusivamente sonido generado por esa ejecución.

El primer JPEG corresponde a t = 0. Si termina un trayecto entre dos instantes de captura, el último fotograma conserva su duración entera y la mezcla se lee hasta ese mismo instante de cierre. El campo `redondeo_final_s` registra el margen, siempre inferior a un fotograma. El JSON contiene el número de pasos, fotogramas y muestras, las acciones realizadas, el resumen de audio y los parámetros medidos con FFprobe. La verificación descodifica ambas pistas y revisa inicio, duraciones, resolución, número de fotogramas, canales y frecuencia.

## Reproducción local

Desde la carpeta del proyecto se necesitan Linux, Python 3.11 o posterior con Playwright, Chromium, FFmpeg con libx264 y AAC, y FFprobe. Si Chromium está en otra ruta, se indica con la variable `CHROMIUM`. La ejecución restringe la afinidad a un máximo de dos procesadores disponibles, también para los subprocesos. El navegador de prueba usa el lanzador local del proyecto y admite exclusivamente una copia del juego de confianza.

```bash
python Pruebas/toma.py ruta --segundos 5
python Pruebas/toma.py ambos --completa
```

El primer comando genera una prueba breve. El segundo genera dos películas independientes, una para la ruta y otra para el ascenso y descenso enlazados. Se puede seleccionar `ruta` o `subida` en lugar de `ambos`. La configuración por defecto es 960 × 540, 12 fotogramas por segundo y sombras activadas. Para reproducir la captura con otra versión del documento, añadir `--juego RUTA_A_JUGAR.html`. La opción `--sin-sombras` selecciona la variante ligera del juego.

Cada ejecución vuelve a escribir sus propios resultados tras comprobarlos. Se conserva la copia temporal durante todo el proceso, aunque se genere otra versión del juego en paralelo. Chromium, los controladores WebGL y la versión de FFmpeg pueden introducir diferencias de píxeles o de codificación. Las medidas y los identificadores permiten distinguir versiones.

### Comprobación sin repetir el viaje

El [verificador](verificar.py) vuelve a calcular la huella de cada MP4, revisa los instantes de presentación de todos los fotogramas y descodifica ambos canales AAC para comparar el nivel eficaz con el PCM anterior a la compresión. También comprueba la continuidad de las medidas de posición registradas cada medio segundo. La comprobación de tiempos se puede repetir sin ejecutar Chromium.

```bash
python Pruebas/Tomas/verificar.py
```

El [control ligero](Ligera.json) programa los mismos cinco segundos con sombras desactivadas y toma solo cinco imágenes en los instantes 0, 1,25, 2,50, 3,75 y 5,00 s. Se conserva el [fotograma central sin sombras](Ligera_150.jpg). El paso entre esos cinco dibujos excede el límite de 0,30 s del reloj de zancada del modelo. Las poses aisladas pueden diferir de las del vídeo, que se dibuja cada 0,083 s. Los costes registrados incluyen la lectura del lienzo con renderizado por software y la carga simultánea de otros procesos. Para repetirlo con la misma versión del juego, ejecutar `python Pruebas/Tomas/perfil.py --juego RUTA_A_JUGAR.html` donde la ruta apunte a un documento con la misma huella digital.

## Procedencia

Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. MDT05 del IGN / SCNE. Dirección General del Catastro, INSPIRE Buildings 40227, sin carácter oficial. Ejes © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Motor [Three.js](../../PrototipoWeb/THREE-LICENSE.txt). [Créditos y condiciones del conjunto](../../Docs/Fuentes.md).
