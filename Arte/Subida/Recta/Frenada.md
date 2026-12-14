# Carrera en los laterales del quiebro

La [ayuda de marcha](pendiente.js) limita la velocidad al entrar a pie en la parte más inclinada de El Salvador desde los laterales. El eje conserva la regla de escalera que ya tenía. Para el exterior se consulta la pendiente del [suelo continuo](../medicion_desembarco.json) bajo el rumbo solicitado. Las [hipótesis de peldaños](LEEME.md) y el [comparador de botas](Cuerpo.md) son ensayos independientes.

## Dónde actúa

* El motor solicita el ajuste en control manual, con el terreno de nube activo y la variante de ciudad, fuera del eje de escalera y sin ramal. El recorrido asistido y los controles de la misión no cambian.
* La referencia longitudinal S se cuenta desde el Teatro Bretón. E crece hacia la izquierda en subida y T = S − 0,12913951 E. El muestreo cubre T 87,92–91,44 m y E −2,325–3,026 m, con un pequeño resguardo comparable al radio de la figura. Se mantiene una zona de aproximación para empezar a frenar antes de poner el pie sobre la pendiente.
* El controlador mide el cambio de altura a lo largo de 40 cm en el sentido pedido. La reducción crece de forma continua entre 23,5 % y 43,5 % de pendiente. Los topes de avance en la parte más empinada son los mismos del eje, 1,15 m/s en subida y 1,36 m/s en bajada. El ajuste no aumenta una velocidad ya limitada.
* La distancia al apoyo inclinado permite calcular la velocidad desde la cual basta frenar a 3,45 m/s². Se reservan 53 cm antes del apoyo y se suaviza la llegada al límite en 16 cm. En el flanco izquierdo de bajada se enlaza con la ayuda previa si todavía queda una pendiente marcada detrás. Esto evita un breve impulso entre ambos tramos.

Se mantienen alturas, calles, obstáculos, posiciones de guardado y reglas de la mula. El mecanismo no presupone una cantidad, un tamaño ni una posición exacta de peldaños. La prueba no cambia el número de plano.

## Mismo mando, dos copias

En una copia externa del motor P7 se retiraron las dos líneas que conectan la ayuda. Después se restituyeron en otro directorio. Se comprobó que el resultado coincide byte a byte con el motor P7, cuyo SHA-256 comienza por `d8aba8d26bee`. El [informe](Frenada.json) incluye las firmas de los motores, los parámetros, la velocidad, las aceleraciones y la traza resumida de las dos pasadas de cada caso.

| Recorrido a 60 Hz | Admitidos | Completados con ayuda | Cambió la traza |
|---|---:|---:|---:|
| Guía completa, ambas direcciones | 2 | 2 | 0 |
| Manual en el eje y a ±88 cm | 12 | 12 | 0 |
| Variante de referencia en los dos laterales | 4 | 4 | 0 |
| Laterales desde parado | 56 | 56 | 52 |
| Laterales con carrera lanzada | 26 | 26 | 24 |
| Cruces transversales | 22 | 22 | 7 |
| **Total** | **122** | **122** | **83** |

El control anterior también completó los 122 casos. De 130 posiciones iniciales, ocho se descartaron por solapar un límite en los dos motores. Las cuatro inferiores comenzaban en T 84,15 m y E entre −1,92 y −1,13 m. Las cuatro superiores comenzaban en T 92,47 m y E +2,78 o +2,94 m. El periodo de simulación acumuló 31.844 pasos en la referencia y 40.711 con la ayuda. Las dos guías conservaron cada lectura de posición, orientación, velocidad, tiempo y posición de la mula. La subida tardó 80,6833 s y la bajada 68,05 s.

En los recorridos laterales, la pérdida de velocidad máxima sin tocar muros fue de 3,52235 m/s². El cálculo usa los puntos anteriores y posteriores a cada paso entre T 85,15 y 93,8 m a más de 33,9 cm de los límites, fuera del eje de 1,12 m. Los choques contra un muro se registran aparte. Por ejemplo, al correr hacia abajo con E −1,60 m, un choque en T 85,49 m reduce la velocidad a 0,20 m/s en una muestra. Esa detención física sigue ocurriendo. El recorrido consigue continuar. Esta prueba evalúa movimientos longitudinales y transversales sin cambiar el mando a mitad de camino.

Se consultó también el límite en ocho rumbos por cada 25 cm de recorrido. No hubo reducción en los 14.224 controles del eje principal, paso y acceso. En El Salvador, la función aislada reconoció 160 orientaciones de 2.968 entre S 85,625 y 92,625 m. El motor omite la llamada en el eje y con guía. Al sustituir el terreno por una altura constante, el límite desapareció en las cuatro rutas.

## Efecto en Elvira

La misma revisión B30 recorrió T 86,65–92,47 m en los dos sentidos, con carrera manual y ocho desplazamientos E de −1,92, −1,60, −1,13, +1,13, +1,52, +1,88, +2,10 y +2,36 m. Se midieron 192 puntos en cada suela y la separación de los vértices de botas, piernas y saya respecto del terreno. La cabeza se midió en coordenadas mundiales. Su variación incluye el ascenso o descenso real del personaje.

| 16 recorridos | [Sin ayuda](Carrera_anterior.json) | [Con ayuda](Carrera_ajustada.json) |
|---|---:|---:|
| Posturas inspeccionadas | 1.775 | 4.112 |
| Penetraciones de más de 1 mm | 0 | 0 |
| Deslizamientos de planta inmóvil superiores a 2 mm | 0 | 0 |
| Menor separación de pierna y terreno | 26,87 mm | 28,36 mm |
| Menor separación de saya y terreno | 79,34 mm | 92,62 mm |
| Flexión máxima de la rodilla | 138,68° | 123,18° |
| Mayor cambio de altura de cabeza en 1/60 s | 73,13 mm | 28,89 mm |
| Muestras con ambas suelas a más de 6 mm del terreno | 399 | 22 |

El cambio de ritmo aumenta el número de posturas por recorrido. El tiempo sin contacto de ambas botas incluye fases aéreas normales de la carrera. Las dos revisiones de mando usaron el mismo controlador de animación, que ya corregía las penetraciones de versiones anteriores. El cambio principal aquí es la menor velocidad y la reducción del movimiento vertical brusco.

## Repetición

Seguir el entorno de [REPETIR.md](REPETIR.md) y ejecutar desde esta carpeta. Se requiere una revisión del motor que ya incluya la llamada a `carreraAlta`. Para probar una revisión anterior se puede usar su copia como `sin` y omitir el paso de retirada. El primer control permite seleccionar otra revisión mediante `--control` y `--marcha`.

```sh
python preparar_cuerpo.py "$RECTA_OUT/activo"
python ensayar_pendiente.py "$RECTA_OUT/activo" "$RECTA_OUT/sin" --retirar
python ensayar_pendiente.py "$RECTA_OUT/sin" "$RECTA_OUT/con"
cmp "$RECTA_OUT/activo/PrototipoWeb/motor.js" "$RECTA_OUT/con/PrototipoWeb/motor.js"
node frenada.mjs "$RECTA_OUT/sin" "$RECTA_OUT/con" --guardar
(
  export PASAJE='{"bandas":[-1.6,1.52,-1.92,-1.13,1.13,1.88,2.1,2.36],"marchas":["correr"]}'
  export S="$RECTA_OUT/sin/Arte/Subida"
  node medir_ladera.mjs --guardar
  mv "$RECTA_OUT/Cuerpo.json" "$RECTA_OUT/Carrera_anterior.json"
  export S="$RECTA_OUT/con/Arte/Subida"
  node medir_ladera.mjs --guardar
  mv "$RECTA_OUT/Cuerpo.json" "$RECTA_OUT/Carrera_ajustada.json"
)
```

Node 24.22.3 en AMD EPYC 9V74 compartido dedicó 3,46 s de CPU al cotejo del mando, 3,69 s a la animación sin ayuda y 5,93 s con ayuda. Estas cifras incluyen la instrumentación, la inspección de la geometría y la escritura de datos de control en memoria. El ensayo carece de dibujo y de costes de GPU.

