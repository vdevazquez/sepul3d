# Andar, girar y apoyar el pie

En la Plaza del Trigo, mantén **W** hasta que Elvira lleve el paso y cambia a **S** sin intervalo. Debe frenar, apoyar y salir en la dirección opuesta. Prueba luego **Mayús + W**, suelta solo Mayús, cambia a **A** y cruza a **D**. Al correr tiene que recorrer más suelo durante la frenada. Para probar una esquina con poca cámara, mantén S al principio y gira suavemente con el ratón hacia la pared.

En la [prueba de El Salvador](../../Arte/Subida/Recta/LEEME.md) se compara la superficie continua con una reconstrucción escalonada de estudio. Las gradas siguen fuera de la partida. El [modelo de marcha](../../Arte/Figuras/Movimiento/LEEME.md) explica el contacto de talón y punta, el giro de cintura y los brazos. Las [pruebas de malla](../Figuras/Movimiento/LEEME.md) examinan las partes del cuerpo en 3D.

## Qué se ha medido

El controlador usa 60 pasos físicos por segundo. El rumbo de Elvira se mide desde el norte, en radianes positivos hacia el este. La cámara puede mirar en otra dirección. Se comparan el [control inicial](Mandos/Anterior.json), la [primera entrega con cambios de movimiento](Mandos/Movimiento.json) y el [control con pivote](Mandos/Giro.json). Los tres informes identifican los ficheros del motor. El punto despejado de prueba queda en E 437321, N 4572022 m en ETRS89 / UTM 30N.

| Orden y medida | Inicial | Con la frenada y el pivote |
|---|---:|---:|
| W desde reposo hasta 1,65 m/s | 0,333 s | 0,350 s |
| Soltar W desde 1,65 m/s, distancia hasta parar | 14,85 cm | 14,92 cm |
| W a S andando, distancia recorrida con el cuerpo mirando a más de 90° del avance | 24,60 cm | 0,00 cm |
| W a S andando, tiempo hasta quedar a menos de 5° del rumbo pedido | 0,917 s | 0,667 s |
| Mayús + W a Mayús + S, inercia en la dirección anterior | 1,661 m | 1,028 m |
| Mayús + W a Mayús + S, tiempo hasta quedar a menos de 5° | 1,400 s | 0,900 s |
| Soltar al correr a 4,20 m/s, distancia hasta parar | 1,015 m | 1,016 m |
| Mayor cambio de velocidad angular en un paso | 5,10 rad/s | 0,61 rad/s |

La proyección en la dirección anterior incluye la frenada. La distancia con el cuerpo de espaldas suma únicamente los pasos en los que la orientación y el avance se apartan más de 90°. Son medidas de la raíz del personaje. Para el deslizamiento de las botas se necesita la prueba de malla.

Se conservan 30 transiciones desde reposo o en movimiento, en ambos sentidos, a 45°, 90°, 135° y 180°, más los arranques rectos. La respuesta empieza en el primer paso físico. Una pulsación breve de S puede hacer girar el tronco sin llegar a dar una zancada. Al cambiar de dirección, la aceleración angular máxima se ha fijado en 36,6 rad/s² y la velocidad de giro manual en 5,55 rad/s. Son ajustes de manejo. Las inversiones lentas de pelvis de la referencia humana llevan más tiempo.

En las 30 transiciones de la última pasada, los intervalos en que se avanza a 1 m/s o más dan un máximo de 24,06° entre la trayectoria y el rumbo. Al invertir W y S, Elvira aún recorre 16,4 cm en su dirección de partida mientras frena. Alcanza 1 m/s hacia el nuevo destino a los 0,533 s andando y a los 0,867 s en carrera. No hay un cambio instantáneo de sentido.

## Media vuelta junto al muro

Con la espalda pegada al muro, un píxel hacia un lado u otro del ratón podía decidir el sentido de una vuelta completa del cuerpo. En una orden cercana a 180° se conserva ahora el lado del apoyo iniciado. En una esquina se limita el primer paso corto si no queda hueco. En [58 maniobras y 17 roces](Mandos/Medias_vueltas.json) se simularon 20.383 pasos, sin contacto de la lente con los muros. Partiendo de reposo y girando la cámara un píxel a la izquierda o a la derecha, la distancia entre los destinos al soltar S fue de 1,68 cm andando y 3,41 cm con Mayús. Al medir un segundo después de soltar, las separaciones fueron 1,80 y 4,22 cm. El alcance de la prueba es la Plaza del Trigo y su entorno inmediato.

Para probar el [giro con el ramal](Mandos/Ramal.json), mantener Mayús + W hacia la mula, parar, pulsar R y girar la cámara en torno a un cuarto de vuelta hacia la pared. El control ensaya ocho tiempos de llegada, tres duraciones del arrastre y ambos sentidos. Se combinan dos posiciones de rueda con cámara ordinaria o reducida. En 192 maniobras y 58.336 pasos, el máximo avance de la cámara desde la toma del ramal fue 25,39 cm en un paso de 1/60 s. La lente comprobada con un radio de 12,5 cm quedó fuera de los muros. Dos lecturas consecutivas sin avance del reloj dieron la misma posición. Algunas vistas entran en la cámara de hombro cerca de la pared. El paso de la cámara incluye la distancia que recorre al girar el ratón.

En la [bajada de El Salvador](Mandos/Teatro.json) la guía prepara la devolución del control cerca del Teatro. Sobre 22 pasadas, el desplazamiento máximo del ojo justo al terminar la guía bajó de 3,404 m a 3,48 mm. En toda la ventana medida, que incluye los 6,9 m anteriores y 48 pasos posteriores, el máximo fue 17,14 cm. En ambas pruebas se mantuvieron las coordenadas del personaje, el ritmo y el terreno. Estos desplazamientos son medidas geométricas por paso físico. El tiempo de dibujo se registra por separado.

## Movimiento y cadencia de dibujo

El navegador conserva el instante de cada pulsación, liberación, arrastre y rueda. Cada paso recoge los sucesos de su intervalo. En un dibujo lento conserva un toque que haya empezado y terminado entre imágenes. Al perder el foco o abrir un menú, se descarta la entrada pendiente. El guardado conserva la posición y la velocidad aceptadas, sin almacenar eventos del teclado.

En el recorrido de giro y carrera `deriva`, al agrupar el ratón por imágenes, el desvío máximo de la posición respecto de 60 Hz llegaba a 46,63 cm con presentación simulada a 30 Hz y a 1,43 m con 8 Hz. Con la lectura por instante coincidieron las 16.560 muestras de cinco recorridos a 60, 144, 30, 24, 15 y 8 Hz, comparadas a siete decimales. Ver [perfiles anteriores](Mandos/RatonInicial.json) y [lectura por instante](Mandos/RatonFechado.json). Se varían los tiempos con los que se llama al bucle real en Chromium. Durante esta medición se omite el dibujo WebGL. El resultado depende de que el navegador entregue las muestras con su tiempo. Un dispositivo que las fusione y no facilite el detalle puede perder información.

En [36 paradas junto a la pared](Mandos/Camara.json), se sueltan Mayús y S en pasos consecutivos. Se comprueba que la figura deje de estar semitransparente al detenerse, que la lente quede fuera del muro y que volver a leer la vista sin avanzar el reloj no añada un movimiento. La reducción de movimiento se ensaya aparte.

## Repetición

Desde la raíz del proyecto con Node 24, Python 3, Chromium y las dependencias de las pruebas web. Los datos de muestra se pueden escribir fuera del proyecto.

```bash
node Pruebas/Movimiento/teclado.mjs --exigir --registro=/tmp/Giro.json
node Pruebas/Movimiento/pulsos.mjs
node Pruebas/Movimiento/hombro.mjs . /tmp/Camara.json
node Pruebas/Movimiento/ramal.mjs . /tmp/Ramal.json
node Pruebas/Mision/Decision/entrada.mjs . /tmp/Vueltas roces vueltas
python Pruebas/Mision/Decision/medias_vueltas.py /tmp/Vueltas /tmp/Medias_vueltas.json
node Pruebas/Mision/Decision/entrada.mjs . /tmp/Cuerda ramales
for toma in ramalI145 ramalD145 ramalI157 ramalD157; do
  node Pruebas/Mision/Decision/ramalTrigo.mjs . "/tmp/Cuerda/$toma.json" "/tmp/$toma.json"
done
lente="$(mktemp -d)"
python Arte/Subida/Recta/congelar.py "$lente/Con"
python Arte/Subida/Recta/ensayar_lente.py "$lente/Con" "$lente/Sin" --retirar
RECTA_OUT="$lente" node Arte/Subida/Recta/fin_teatro.mjs "$lente/Sin" "$lente/Con" --guardar
node Pruebas/Mision/Decision/entrada.mjs . /tmp/Trigo
node Pruebas/Mision/Decision/entrada.mjs . /tmp/Esquinas giros
python Pruebas/Movimiento/reloj.py PrototipoWeb/Jugar.html /tmp/Raton.json
python Pruebas/Movimiento/charla.py PrototipoWeb/Jugar.html /tmp/Conversaciones --reloj
python Pruebas/Movimiento/charla.py PrototipoWeb/Jugar.html /tmp/Estrecho --ancho 414 --alto 872 --eco
```

El comparador de dos Jugar.html recibe rutas de versiones guardadas por separado y admite los ZIP de distribución. El [guion del Trigo](Trigo.json) envía las mismas teclas a ambas desde la partida nueva. El ángulo vertical y la rueda parten de 0,144 rad y 3,26 m. La primera imagen corresponde al instante 1/30 s. Cada una recoge dos pasos de simulación. El [registro del vídeo](Mandos/Video.json) identifica los HTML y los cuadros concatenados de las ediciones «Plano 10» y «Movimiento». La grabación sin audio no sirve para calcular los FPS.

```bash
python Pruebas/Movimiento/caracter.py /ruta/a/Plano10.zip /tmp/Plano10
python Pruebas/Movimiento/caracter.py /ruta/a/Movimiento.zip /tmp/Movimiento
python Pruebas/Movimiento/comparar.py /tmp/Plano10 /tmp/Movimiento /tmp/Teclado.mp4
```

El montaje verifica el guion, el método, las dos resoluciones, la versión de Chromium, el tiempo de cada cuadro y las firmas JPEG antes de invocar FFmpeg. Utiliza libass, libx264 y las fuentes Noto Sans, Noto Serif y DejaVu Sans Mono. Los dos lienzos se conservan a escala nativa. Los rótulos van en bandas independientes. La compresión de vídeo es con pérdida.

## Referencia humana

Se han usado 48 tomas de la [base de captura de movimiento de Carnegie Mellon](http://mocap.cs.cmu.edu/). Los originales se consultan en origen. El proyecto conserva las URL, SHA-256, métodos y resultados. The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

- [Inventario ASF y AMC](Tomas_CMU.json). Coordenadas métricas, Y arriba. La escala aplicada al esqueleto es 0,0254/0,45. Los archivos contienen sus propias bases de articulación. La rotación de cada segmento se expresa en esa base antes de acumular la transformación de sus ascendientes.
- [Cotejo con C3D](Cotejo_CMU.json). Coinciden los recuentos en 32.974 cuadros. Para 79_25, 139_02, 143_11 y 143_17 se usa la frecuencia de 60 Hz de sus registros, y para el resto 120 Hz. En 28 tomas se pueden comprobar centros articulares virtuales. Son dos exportaciones de una misma captura. Los extremos del pie difieren hasta unos 13 cm según la definición de articulación y no se usan como si fuesen marcadores de suela.
- [Giros de pelvis](Giros_CMU.json). Velocidades angulares sobre el plano, con filtrado gaussiano de 34 ms y avance filtrado a 65 ms. Se separan giros de un cuarto de vuelta y cambios de sentido. En cada grupo se indican velocidades y duración de los máximos. La animación combina curvas propias y el contacto calculado con la calle. La muestra sirve para contrastar magnitudes.

Con NumPy, SciPy y ezc3d 1.6.3, imprimir los enlaces y colocar los archivos consultados en una carpeta externa. `cinematica.py` verifica los originales antes de crear NPZ locales. Para un ensayo parcial se puede añadir `--solo 83_27 83_35 143_17`. Los contrastes completos necesitan las 48 tomas.

```bash
python Pruebas/Movimiento/cinematica.py /ruta/CMU --enlaces
python Pruebas/Movimiento/comprobar_cmu.py /ruta/CMU --enlaces
python Pruebas/Movimiento/cinematica.py /ruta/CMU
python Pruebas/Movimiento/comprobar_cmu.py /ruta/CMU
python Pruebas/Movimiento/giros_cmu.py /ruta/CMU
```

## La cuerda junto a la fachada

El giro hacia la izquierda después de correr 145 pasos y parar 12 quedó registrado en [la toma doble](Mandos/Ramal_video.json). El mando recoge el ramal en el paso 158. La cofia se desvanece al retroceder la cámara contra la fachada. En la primera toma la cuerda entera desaparecía entre los pasos 185 y 261, aunque la anilla de la cabezada seguía delante. La corrección proyecta el agarre de la mano al encuadre. Cuando se encuentra fuera de campo continúa dibujando los tramos entre la mano y la anilla sin acortarlos. Si el punto de agarre fuese visible sin la mano, se evita dejar un extremo en el aire.

Los dos juegos produjeron la misma trayectoria y la misma vista. Cambiaron exactamente 77 de los 240 JPEG capturados, los que antes perdían el ramal. De 0 a 4 s se ven los pasos 91 a 330, después los pasos 146 a 295 se repiten a un cuarto de velocidad. Las dos ventanas se grabaron a 640 × 432, sin interfaz ni sonido. Son 840 cuadros H.264. No miden el rendimiento de la máquina.

Para la comprobación de visibilidad se dispara un rayo al centro de cada uno de los diez tramos que quedan dentro de la pantalla. Las mallas de Elvira y de la mula pueden taparlos. Se cuentan los instantes sin ningún centro libre después de tomar el ramal y antes de soltarlo. En cada secuencia se proyectaron 495 instantes a 60 Hz. Ni el ancho físico de la cuerda ni otras mallas del entorno se usan en ese recuento.

| Prueba | 1152 × 648 | 640 × 432 | 414 × 872 |
|---|---:|---:|---:|
| Derecha tras 145 | 0 | 0 | 0 |
| Izquierda tras 145 | 0 | 0 | 23 |
| Derecha tras 157 | 18 | 18 | 18 |
| Izquierda tras 157 | 7 | 7 | 21 |

La línea permaneció habilitada en los 5.940 instantes y se mantuvo sujeta por ambos extremos. En vertical la pantalla estrecha aún deja fuera tramos de la cuerda. Los informes incluyen el estudio anterior a 30 Hz en [Cuerda](Mandos/Cuerda) y las comprobaciones a 60 Hz en [Pantalla](Mandos/Pantalla), [Video](Mandos/VideoRamal) y [Movil](Mandos/Movil). Autoevaluación.

```sh
python Pruebas/Movimiento/toma_ramal.py /ruta/Pisadas.zip /tmp/Antes
python Pruebas/Movimiento/toma_ramal.py PrototipoWeb/Jugar.html /tmp/Despues
python Pruebas/Movimiento/giro_ramal.py /tmp/Antes /tmp/Despues /tmp/Ramal.mp4
node Pruebas/Mision/Decision/ramalTrigo.mjs . /tmp/Cuerda/ramalI145.json /tmp/Vertical.json --60 --ancho=414 --alto=872
```
