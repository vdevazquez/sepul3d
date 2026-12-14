# Elvira en la Subida de El Salvador

En el eje de la cuesta se puede comparar la animación sobre dos superficies. La primera es el suelo continuo de la partida. La segunda es la hipótesis de diez gradas de [Recta.blend](Recta.blend). Se mantiene una sola simulación de desplazamiento, con la misma velocidad, cota de raíz y cámara en las dos vistas. Ambas animaciones son de estudio.

El comparador **Elvira_en_El_Salvador.html** funciona localmente con WebGL 2. La vista de perfil mantiene los ejes a escala. En 3D se aprecia la separación de las piernas y en Botas se puede inspeccionar la planta junto al bisel de la piedra. La sección de terreno se recorta únicamente para ver el apoyo. Las dos superficies laterales que cierran el dibujo carecen de valor arqueológico o constructivo. El [paquete de consulta](Paquete_cuerpo.json) reúne el HTML, dos imágenes y la [guía breve](Guia_del_paso.txt).

| Control | Función |
|---|---|
| Espacio | Iniciar o pausar |
| Flechas izquierda y derecha | Retroceder o avanzar una muestra de 1/60 s |
| Mayús y flechas | Retroceder o avanzar diez muestras |
| Inicio y Fin | Ver la entrada o la salida |
| Barra horizontal | Elegir un instante de la simulación |
| Subir y Bajar | Cambiar de sentido y conservar la posición más próxima |
| Normal y Rápido | Alternar los topes de avance de 0,35 y 0,65 m/s en la parte central |
| ×1, ×½ y ×¼ | Cambiar la velocidad de reproducción sin alterar los apoyos |

El corte de la derecha conserva 360 triángulos del grupo de granito del [GLB](Recta_10.glb). Se trasladan únicamente los dos límites de extrusión lateral hasta E −0,385 m y E +1,28 m. Cada arista mantiene su coordenada oblicua T y su cota. Los dos encuentros con el terreno son superficies de transición de este ensayo. Por debajo de la primera arista se alcanza Z 105,352879 m a 13,8 cm de su frente. Por encima de la última se conserva Z 107,356743 m en 19,2 cm. La interpolación se restringe a las entradas. El desnivel y la profundidad de cada grada siguen el [perfil contrastado](Perfil_recta.json).

[Perfil de subida](Apoyos/Perfil_subida.png) · [Perfil de bajada](Apoyos/Perfil_bajada.png) · [Vista en 3D](Apoyos/Volumen_subida.png) · [Botas al subir](Apoyos/Botas_subida.png) · [Botas al bajar](Apoyos/Botas_bajada.png) · [Tableta](Apoyos/Seccion_948.png) · [Teléfono](Apoyos/Seccion_390.png)

![Elvira sube a igual ritmo sobre la rasante continua y la hipótesis de diez gradas](Apoyos/Perfil_subida.png)

## Cuerpo completo y contacto con el suelo

La [prueba de movimiento](medir_ladera.mjs) cubre el tramo T 86,65–92,47 m en ambos sentidos, con tres franjas de paso manual en E −1,60, 0 y +1,52 m, a dos ritmos, y una pasada asistida por sentido. S es la longitud del eje desde el Teatro Bretón. T descuenta la oblicuidad medida mediante T = S − 0,12913951 E. Este ensayo se circunscribe al extremo alto de El Salvador. El perfil completo y las advertencias de medición están en [el estudio geométrico](LEEME.md).

En [la serie B30](Cuerpo.json) se completaron los 14 recorridos en los dos suelos. Para cada uno de los 9.291 instantes por superficie se calcularon 192 puntos en cada suela y se comprobaron todos los vértices de las dos cañas, las dos botas y la saya. Son 3.567.744 consultas de suela por superficie. No hubo penetraciones superiores a un milímetro en esa muestra. La medición es discreta. No descarta contactos entre los puntos muestreados, en otro lugar o en una postura distinta.

| Comprobación | Continua al mismo ritmo | Diez gradas |
|---|---:|---:|
| Penetración máxima medida en la suela | 0 mm | 0,293 mm |
| Menor separación de pierna y piedra | 29,03 mm | 23,83 mm |
| Menor separación de saya y piedra | 98,35 mm | 35,37 mm |
| Movimiento máximo de la bota apoyada sin rodar | 0 mm | 0,507 mm |
| Mayor cambio de altura de la cabeza en una muestra | 18,71 mm | 19,72 mm |
| Flexión máxima de la rodilla | 103,80° | 119,59° |
| Tiempo mediano de preparación de una postura | 161 μs | 224 μs |

El [enlace longitudinal](pasaje.mjs) recoge el apoyo más estable al entrar. El pie libre llega primero al punto de relevo. Cada pie se ancla después en coordenadas mundiales. Al bajar, la pelvis empieza a descender antes del contacto del talón para evitar una extensión brusca al final del vuelo. Al salir se devuelve el apoyo al controlador ordinario. Las referencias de movimiento y la diferencia entre cámara y cuerpo se explican en [Movimiento.md](Movimiento.md).

La variante de ritmo reducido adelanta la frenada 55 cm alrededor de los cambios de pendiente inferidos. Se utilizó exclusivamente para el ensayo de marcha sincronizada. El [primer control sin esa limitación](Cuerpo_previo.json) usaba la revisión histórica B12. En dos carreras laterales de subida se detectaron 69 incidencias de pierna o saya. Al bajar, la cabeza cambió de altura hasta 15,12 cm en una muestra. Para el comportamiento más reciente del cuerpo y el mando sobre el terreno continuo, véase el [contraste específico de carrera](Frenada.md). Durante una carrera normal puede existir una fase sin contacto de ambas botas. Por eso se contabiliza aparte la separación simultánea del suelo.

## El talón en la entrada

Al iniciar el descenso desde la plataforma, el controlador de la calle aún estaba girando la suela alrededor de su punta. El primer enlace de prueba ponía la planta horizontal en un solo instante. Se detectó el problema al comparar los ángulos de cada rodilla y el desplazamiento del tobillo en muestras consecutivas. La revisión conserva la rotación inicial, permite que termine mientras se acomoda el primer paso y prepara el apoyo a 1,48 m de la arista superior o 0,94 m antes de la inferior. Estas dos distancias son ajustes de animación.

La [comparación de entradas](Entrada.json) conserva las lecturas de posición, cota y velocidad en cada uno de los 2.586 instantes del eje. Al bajar se mide hasta llegar a 51 cm del último canto. Al subir se termina a 35 cm del primero. La última columna mide cuánto cambia el vector de desplazamiento de un tobillo entre dos intervalos de 1/60 s.

| Entrada | Mayor cambio de flexión antes | Después | Cambio del desplazamiento antes y después |
|---|---:|---:|---:|
| Bajada normal | 48,92° | 9,40° | 124,93 → 10,07 mm |
| Bajada rápida | 48,92° | 12,59° | 124,93 → 14,94 mm |
| Subida normal | 16,25° | 16,25° | 62,56 → 21,27 mm |
| Subida rápida | 16,25° | 16,25° | 62,56 → 22,57 mm |

Adelantar una entrada o esperar al siguiente apoyo puede cambiar qué pie llega primero. En el centro, al comparar en cada instante la rodilla más flexionada y la menos flexionada sin distinguir el lado, los ángulos cambian como máximo 2,09°. Si se conserva el lado anatómico, la fase opuesta produce diferencias de hasta 72,42°. Esta inspección se ha hecho en los recorridos longitudinales indicados. Quedan por validar otras velocidades de llegada y las salidas desde una posición intermedia.

## Verificación en navegador

En [Chromium 156](Comparador_web.json) se abrió el archivo completo de 4.330.695 bytes en memoria. Se comprobaron los dos sentidos y los dos ritmos frente a los cálculos de Node. En los 2.586 instantes del eje, con dos suelos y dos piernas por suelo, coincidieron los 10.344 estados de apoyo. Los 10.344 ángulos de rodilla y los registros de posición, cota y velocidad coincidieron dentro del redondeo de siete decimales. Se probaron veinte operaciones de teclado y botones y se revisaron las siete capturas con anchos de 1.366, 948 y 390 píxeles. No se registraron peticiones externas, errores ni advertencias.

La máquina usó un único núcleo lógico y WebGL por software con ANGLE y SwiftShader. La primera imagen tardó 17,94 s en estar disponible y el control completo con capturas tardó 283,65 s. Cada vista de cuerpo completo dibujó 63.468 triángulos entre los dos recuadros. En el acercamiento a las botas se dibujaron 41.628. El tiempo de ejecución incluye la generación de posturas, interacción, verificaciones y lectura de imágenes. El comparador conserva las posturas de cada recorrido en memoria durante la sesión.

## Alcance

La marcha recta no acredita el número de gradas, su despiece ni el cierre de los pretiles. Una prueba independiente estudia el cambio de frente, la parada sobre una huella y la reanudación. El comparador no incorpora esos casos, el tráfico, el ramal, la escena común ni las reglas de guardado. Tampoco ofrece una estimación de imágenes por segundo en Unreal Engine. Los tiempos de preparación de postura se midieron en Node 24.22.3 con un AMD EPYC 9V74 compartido y no incluyen el dibujo de la escena. El coste de la comprobación exhaustiva de contactos se registra por separado del tiempo de animación.

Los [controles de reapertura](Reapertura.json) se ejecutaron con Blender 4.3.2. Se leyeron seis cámaras, las tres soluciones de escalera, los dos paños y el remate. Las coordenadas de los seis GLB, con 31.872 triángulos en conjunto, coincidieron a la precisión de las posiciones de Blender tras reimportarlos. Este cotejo comprueba la transferencia entre ficheros.

## Repetición

Seguir la preparación general de [REPETIR.md](REPETIR.md) desde esta carpeta. El comparador se construye con el controlador de marcha de la revisión de prueba. En una revisión que ya contiene `viraje.js` y `locomocion.js` se puede omitir `--control` y `--marcha`. Para reproducir la medición inicial se ensayaron un conjunto de mando V13 y las figuras B30, identificados por las sumas de [Cuerpo.json](Cuerpo.json). La comparación con versiones nuevas debe registrar sus sumas.

```sh
python preparar_cuerpo.py "$RECTA_OUT/entrada" --control "$MANDO" --marcha "$MARCHA"
python integrar.py "$RECTA_OUT/entrada" "$RECTA_OUT/paso" --solo-paso --opciones '{"paso":{"guarda":0.55}}'
(
  export S="$RECTA_OUT/paso/Arte/Subida"
  PASAJE='{"modos":["continua","n10"]}' node medir_ladera.mjs --guardar --trazas
  python testigo_talon.py "$RECTA_OUT/testigo"
  (
    export RECTA_OUT="$RECTA_OUT/testigo"
    PASAJE='{"modos":["n10"],"bandas":[0]}' node "$RECTA_OUT/medir_ladera.mjs" --guardar --trazas
  )
)
python comparar_entrada.py "$RECTA_OUT/testigo" "$RECTA_OUT"
node montar_cuerpo.mjs "$RECTA_OUT/paso"
MSAA=1 LP_NUM_THREADS=1 python vistas_cuerpo.py
python paquete_cuerpo.py
```

La opción `--trazas` guarda lecturas temporales T_*.json que permiten contrastar las cuatro pasadas del eje contra el navegador. El archivo [Comparador.json](Comparador.json) contiene las sumas de la copia local y del comparador. El [testigo de talón](testigo_talon.py) recupera en una carpeta nueva el código de la primera entrada y verifica su suma. La comparación lee las dos series y calcula diferencias a paso constante. Las revisiones posteriores del mando y de las figuras pueden dar otros resultados. No se toca la carpeta de la partida.
