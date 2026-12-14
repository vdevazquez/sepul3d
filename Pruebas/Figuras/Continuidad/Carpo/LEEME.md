# Cómo apoya y gira la mula

En la primera vista la mula parecía encogida. La pata más cercana mantenía 53,8° de flexión en el carpo incluso con el casco apoyado. En la segunda, con la misma posición de Elvira, del casco, la carga y el ramal, la flexión baja a 12,1°. Las capturas usan el modelo de calle y la partida 05, en la que S2 está aún sobre la mula.

| Instante | A, postura inicial | E, seleccionada | F, alternativa |
|---|---|---|---|
| Parada, tic 129 | [A](Vista/Reposo_129_A.jpg) | [E](Vista/Reposo_129_E.jpg) | [F](Vista/Reposo_129_F.jpg) |
| Avance, tic 194 | [A](Vista/Marcha_194_A.jpg) | [E](Vista/Marcha_194_E.jpg) | |
| Avance, tic 208 | [A](Vista/Marcha_208_A.jpg) | [E](Vista/Marcha_208_E.jpg) | |

El ensayo inicial selecciona la articulación entre brazuelo y caña. Se probaron cinco alternativas sobre cada pose de la referencia A. E deja una pequeña reserva de longitud en apoyo y la amplía según la altura del casco en vuelo. En los 1.392 pasos de cálculo de Los Fueros la traslación máxima de la rodilla delantera bajó de 132,4 a 95,5 mm por tic. El máximo giro del brazuelo bajó de 14,72° a 9,56°. En la prueba corta de parada, en cambio, este último máximo pasó de 5,97° a 8,38°. F tendía a quedar más recogida y en la misma parada llegó a 8,87°. Los perfiles restantes están en [Control](Control.json). Estas mediciones aíslan la articulación manteniendo las matrices de los cuatro cascos, la anilla y S2. Las cifras del navegador y el banco pueden variar por la fase del paso al reanudar una partida. Cada comparación visual parte de la misma fase.

## Los cuatro apoyos

Al girar la mula de la partida 05 hacia la plaza, la raíz rotaba sin avanzar. El reloj de marcha quedaba detenido y los cascos se deslizaban al recolocarse. Un casco trasero se movió 221,66 mm en un solo tic de apoyo. Además, al recoger el paso en recta, la mano y el pie del mismo lado cruzaban sus mallas durante el vuelo. Los cambios conjuntos se reproducen con [girar.inc](girar.inc). Se mantienen el centro de giro, las dimensiones de los segmentos y la trayectoria del controlador.

* Al pivotar, la mula levanta y coloca de nuevo una diagonal mientras la otra permanece plantada. El extremo del paso se adelanta ligeramente en el lado interior del giro para mantener la anchura.
* Al arrancar, la altura crece de forma gradual. En curva, el último casco apoyado espera un relevo mientras tenga alcance. La transición al paso rápido cambia la amplitud de las patas gradualmente.
* En el vuelo la mano se adelanta y el pie trasero se recoge más tarde. Esa corrección vuelve a cero al tocar el suelo. En los dos segmentos traseros queda una reserva de flexión de 20 mm para pasar por la extensión sin bloquear el corvejón.

Las diez secuencias comunes conservan los movimientos de la raíz y las matrices mundiales de la anilla y de ambos sacos. Las secuencias incluyen la toma desde el Trigo, la llegada libre, la salida desde la partida 05 con uno o dos sacos, el reposo y el paso del Azogue en ambos sentidos. Tres pruebas adicionales del mismo grupo fuerzan el giro sobre el sitio a ±2,9 rad/s y la inversión periódica del sentido.

| Medida en esas 6.407 poses | [Antes](Antes.json) | [Después](Despues.json) |
|---|---:|---:|
| Pares de piezas con cruce demostrado de arista y triángulo | 1.020 | 0 |
| Movimientos de más de 0,01 mm entre apoyos consecutivos | 1.350 | 0 |
| Tics sin casco en el suelo | 15 | 0 |
| Mayor desplazamiento de casco, incluido el vuelo | 221,66 mm | 126,61 mm |
| Máximo arco de un segmento superior en un tic | 22,64° | 14,28° |
| Recuperaciones de apoyo tras alzarse 12 mm o más | 313 | 528 |

La mayor parte del incremento de pisadas se debe a los tres pivotes sintéticos. Antes, en esos giros el animal se desplazaba con los cascos apoyados. Los giros nuevos generan pasos de recolocación con su sonido correspondiente. La mano y la caña también se desplazan algo más al cruzar el Azogue en vuelo. En la vuelta, el máximo de casco en un tic sube de 89,1 a 99,7 mm.

## Retoma del ramal y paso por la puerta

Se añadieron [ocho secuencias](Ampliado.json) con llegada hasta el patio, Trigo con y sin nueva toma, entrega y nueva toma en ambos sentidos del Azogue con uno o dos sacos y seis cambios rápidos del ramal. El total de 18 pruebas comprende 21.019 poses y 504.456 contrastes de volumen a 60 Hz. La separación mínima garantizada por las cotas de esta prueba es 23,60 mm entre cascos, 45,33 mm entre cañas y 32,49 mm entre un casco y la caña de otra extremidad. No se detectaron desplazamientos superiores a 0,01 mm en 49.409 pares de apoyos consecutivos.

Se revisan las [mallas reales de las patas](volumen.mjs). Por extremidad se usan la malla de casco y la de caña con menudillo. Se contrasta cada una con las otras tres extremidades. La prueba de separación parte de esferas o cápsulas que contienen todos sus vértices. Para las piezas próximas se proyectan todos los vértices sobre cuatro ejes. Cualquier eje con intervalo libre demuestra separación. Si falta esa prueba se buscan cruces de aristas contra triángulos en ambos sentidos. El recuento anterior es un mínimo demostrado. En la versión corregida ningún par quedó sin prueba de separación. Estas cotas se refieren a los instantes muestreados y a esas cuatro extremidades. Las partes altas de la pierna se solapan intencionadamente en las articulaciones y no se incluyen.

En la [prueba independiente del umbral](Umbral.json) con S2, en 1.291 muestras el margen mínimo respecto a la jamba fue 26,44 cm al ir y 44,13 cm al volver. La distancia vertical mínima al dintel de ensayo fue 46,28 cm. La cámara conservó al animal y el rayo a la cabeza de Elvira quedó libre. El torso quedó tapado en 99 muestras de ida y 10 de vuelta, y existen ocultaciones parciales de las botas. Las medidas corresponden a la geometría de ensayo del Azogue.

Las comprobaciones de suelo son internas al modelo. La precisión de la aritmética sobre las caras de la calle no acota el error de medición respecto al pueblo. El ajuste se aplica en el prototipo de Three.js cuando se proporciona el suelo. [Igualdad](Igualdad.json) verifica el mismo resumen criptográfico de los vértices, atributos, índices y matrices de escena en 900 poses sin terreno de mula y 900 de oveja por versión. Se conservan los recursos de exportación anteriores. La marcha corregida en suelo sigue pendiente de validación independiente en Unreal.

## Repetición

Desde `Pruebas/Figuras`, Node 24 con las dependencias de `PrototipoWeb`, Python 3 y una consola de tipo bash. Las rutas temporales pueden cambiarse mediante `DESTINO` y `FIGURAS`. El montaje de prueba conserva el motor y la escena históricos. Los comandos no modifican el prototipo.

```bash
python -B Continuidad/Carpo/comprobar.py
python -B Continuidad/Carpo/preparar.py
export ESCENA=AN2 MOTOR=Continuidad/AN2/motor.js.txt
node --import ./Continuidad/fijar.mjs Continuidad/Carpo/probar.mjs
SERIE=Antes node --import ./Continuidad/fijar.mjs Continuidad/Carpo/apoyos.mjs
export FIGURAS=/tmp/figurasCandidato.js
SERIE=Despues node --import ./Continuidad/fijar.mjs Continuidad/Carpo/apoyos.mjs
CASOS=trigoLargo,trigoRetoma,fuerosLargo,idaRetoma,azogueRetoma,idaRetomaDoble,azogueRetomaDoble,rapida SERIE=Ampliado node --import ./Continuidad/fijar.mjs Continuidad/Carpo/apoyos.mjs
HZ=60 BREVE=1 SALIDA=Continuidad/Carpo/Umbral.json node --import ./Continuidad/fijar.mjs Apoyo/Ramal/cruce.mjs
node Continuidad/Carpo/igualdad.mjs
python -B Continuidad/Carpo/comprobar.py
unset ESCENA MOTOR FIGURAS
```

`carpo.diff` contiene el ensayo inicial del perfil E aislado. `propuesta.diff` incorpora ese perfil junto con el ajuste de los cuatro apoyos. Se puede regenerar el segundo mediante `PARCHE=propuesta.diff python -B Continuidad/Carpo/preparar.py`. Las siete fotografías del primer estudio se conservan con sus [huellas](Vista/tomas.json). Su reconstrucción exacta requiere la página histórica AN2, Playwright, Chromium y la primera ejecución del guion de calle que precedió a estas tomas.

```bash
JUEGO=/ruta/a/JuegoAN2.html SERIE=Relectura CARPO=Relectura CASOS_CARPO='{"Reposo":{"129":"AEF"},"Marcha":{"194":"AE","208":"AE"}}' python -B Continuidad/control.py
```
