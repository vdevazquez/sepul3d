# Giro de la mula junto a un muro

[Mediciones](Comparacion.json) · [Posiciones](Lugares.json) · [Prueba del ramal](Cordon/LEEME.md) · [Doble rasante de Fernán González](Talud/LEEME.md)

Una mula con dos sacos puede tener sitio para el centro del cuerpo y golpear el muro con la grupa al darse la vuelta. El ensayo enfrenta al animal animado, con el segundo saco de la misión, a las aristas de colisión que ya existen en el mapa. Se conservaron todos los puntos de partida para poder comparar los cambios de giro con idénticas órdenes.

## Maniobras y control del volumen

Se probaron 2.076 propuestas en ejes de calle existentes y en los accesos del Azogue. De las 426 que pasaron el filtro local, se escogieron 16 que combinan lado del muro y sentido de la pendiente. Cuatro se sitúan en el Azogue y doce en calles con cuesta. Las coordenadas horizontales de `Lugares.json` son Este menos 437250 y Norte menos 4572050, en EPSG 25830. La comprobación inicial de paso no exige continuidad de toda la superficie entre las dos raíces. El talud de Fernán González muestra el límite de esta selección.

El guion de flanco dura 408 tics. El de vuelta dura 393, con una suelta en el 166 y un intento de retoma en el 220. Las entradas laterales se invierten según la pared más próxima. La física, las articulaciones y la consulta de volumen avanzan a 60 Hz. La distancia a las fachadas se calcula utilizando el segmento de cada cara en su intervalo de altura, con los triángulos animados. El control de Elvira proyecta primero la malla sobre el terreno y después recorta los triángulos candidatos a la altura de su cilindro de 0,275 m de radio y 1,84 m de alto.

| Código ensayado | Tics con cruce de pared | Sin contar la cola | Proyección sobre el disco de Elvira | Tics con la mula fuera del dibujo en 6.400 muestras |
|---|---:|---:|---:|---:|
| AN9 | 1.890 | 1.882 | 1.654 | 378 |
| A, cuello y giro por distancia libre | 1.509 | 1.298 | 1.831 | 378 |
| B, grupo trasero y carga | 1 | 0 | 262 | 201 |
| C, envolvente ajustada | 0 | 0 | 26 | 194 |
| Integración del giro | 0 | 0 | 26 | 194 |

Cada fila comprende 32 maniobras y 12.816 tics. En la toma de contacto se contabilizan las ocultaciones a la frecuencia de dibujo del ensayo. En la integración, los 26 solapes de las proyecciones son de la misma vuelta junto al 0571. Al recortar en altura quedan cero contactos con el cilindro y al menos 45,26 cm de margen. Las raíces llegan a estar separadas verticalmente por más de dos metros en ese borde. El [contraste con los puntos de suelo](Talud/Perfil.html) explica por qué sigue siendo un caso de movimiento pendiente de investigación.

La versión C usa la pendiente entre 35 cm antes y después del centro, limitada al 30 % en valor absoluto para orientar las tres cápsulas. Los radios son 0,365 m en cabeza y grupa y 0,595 m en la anchura de la carga. En un cambio de sentido junto a una pared se estudian ambos giros. Si falta espacio se prueba un desplazamiento transversal de hasta 0,72 m/s, con nueva comprobación de la persona, obstáculos y escaleras. Si aún falta sitio, diez bisecciones limitan el paso admitido. El centro conserva su disco de 0,57 m. Es una envolvente de juego ajustada a esta figura. No mide por sí sola la transitabilidad de toda la villa.

## Salir del rincón y recuperar el ramal

La carpeta `Activo` corresponde a la integración del giro, anterior a la protección en escaleras. Reproduce la trayectoria de C en las 32 maniobras. Se aceptaron las 32 órdenes de ramal. El control adicional de la misión conserva seis itinerarios completos y las mismas firmas de trayectoria que C, con 178.841 tics y 83 acciones registradas sin fallo. Son conteos del guion de esa revisión. Las firmas de código y recorrido figuran en [Viaje.json](Activo/Viaje.json).

Desde el final de la retención más larga se vuelven a ejecutar las ocho direcciones de teclado durante 42 tics. En 31 de 32 pruebas es posible alejarse 25 cm en 33 tics o menos. En la otra, la retoma ocurría sobre un peldaño de la calle del Conde de Sepúlveda. [El registro de la corrección](Peldaños/Escalera.json) documenta el aviso «Sal de los peldaños. Solo puedes tomar el ramal desde la calle». La orden en el tic 220 conserva el estado. Se puede volver a tomar el ramal con S+D en el tic 255, con D en el 261 o con S en el 264. Las tres retomas conservan las posiciones. Un ensayo aparte permuta las raíces para comprobar el rechazo si la mula es quien está en los peldaños.

Los cambios de dirección y el paso lateral se evalúan en el motor. El [acabado del ramal](Cordon/LEEME.md) añade la postura del brazo y la forma de la cuerda en el dibujo. Sus contactos visuales se registran por separado.

## Repetición

Desde `Pruebas/Figuras`, con Node 24, Three.js y Python. La primera línea contrasta los registros conservados. Para simular de nuevo, las importaciones se redirigen solo en el proceso del ensayo. Los archivos `.js.txt` son las versiones comparadas.

```bash
set -e
d=Continuidad/Hilo/Flanco
python -B "$d/comparar.py"
python -B Continuidad/Carpo/preparar.py
python -B Continuidad/Hilo/Costura/preparar.py
export ESCENA=AN5 VERSION=AN9 FIGURAS=/tmp/figurasRemiendo.js GEO="$d/geoSegmento7.js.txt"
export MOTOR="$d/Activo/motor.js.txt" CONTACTO="$d/Activo/contactoMula.js.txt"
env SALIDA=Activo/Presion.json node --import "./$d/bifurcar.mjs" "$d/encerrar.mjs"
env SALIDA=Activo/Volumen.json ALTURA=1 node --import "./$d/bifurcar.mjs" "$d/volumen.mjs"
env SALIDA=Activo/Salida.json node --import "./$d/bifurcar.mjs" "$d/salida.mjs"
env SALIDA=Activo/Viaje.json node --import "./$d/bifurcar.mjs" "$d/viaje.mjs"
export MOTOR="$d/Peldaños/motor.js.txt" CONTACTO="$d/Peldaños/contactoMula.js.txt"
env SALIDA=Peldaños/Escalera.json node --import "./$d/bifurcar.mjs" "$d/escalera.mjs"
```

`elegir.mjs` genera las posiciones a partir de AN9. `preparar.py` admite `VARIANTE=A`, `B` o `C` y escribe las copias correspondientes. Para repetir una fila, se cambian los dos módulos por los de esa carpeta. Se puede limitar `volumen.mjs` con `LUGARES=15 PLANES=vuelta`. Los controles de ruta dependen además de `Pruebas/Mision/recorrer.mjs` y de la versión de los datos ambientales. El control de escaleras toma la copia histórica del estado inicial. El cotejo del ramal en [Cordon](Cordon/LEEME.md) utiliza la partida de plano 8.
