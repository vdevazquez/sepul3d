# Ensayos de la escalera y la continuidad de las partidas

El [comparador de Elvira](Cuerpo.md) demuestra que las botas pueden buscar un apoyo en una hipótesis de diez módulos. La [medición de la escalera](LEEME.md) deja abierto el recuento real. Se han estudiado por separado tres consecuencias que tendría materializarla en el juego.

* El paso sobre los módulos exige otra cadencia. Con un cambio general de velocidad también se alteraría el tiempo de las guías.
* Al mirar cuesta abajo, el terreno y las ramas bajas limitan el movimiento del objetivo. La cámara puede mejorar con la rasante actual, con independencia del número de peldaños.
* Dar volumen de colisión a los pretiles o extender la prohibición de entrar con la mula puede dejar una partida previa en una posición inválida.

La partida sigue en **plano 10**. El comparador y las variantes de esta investigación se construyen en carpetas de prueba. Ninguna escribe en el almacenamiento del navegador.

## Marcha y cámara de la primera prueba conjunta

Se tomaron tres copias físicas del prototipo con mando P7 y figura B30. La primera mantiene la [limitación de la carrera lateral](Frenada.md). La segunda añade el ritmo del comparador al ancho completo de la hipótesis, incluidas las guías. La tercera suma la protección de [enfoque.mjs](enfoque.mjs) con una reserva vertical de 31,5 cm. La protección utiliza la rasante activa. La elevación de la última hipótesis se consulta por separado para detectar conflictos.

[34 trayectos por copia](Ritmo.json) · [208 pruebas de enfoque al ritmo ordinario](Camara_P7.json) · [208 con el ritmo de estudio](Camara_Paso.json)

| Medida en los 34 trayectos | Inicial | Con paso de estudio | Con paso y enfoque |
|---|---:|---:|---:|
| Trayectos completos | 34 | 34 | 34 |
| Instantes simulados a 60 Hz | 9.251 | 22.081 | 22.081 |
| Mediana de la travesía a pie | 4,68 s | 13,42 s | 13,42 s |
| Mediana en carrera | 4,45 s | 7,80 s | 7,80 s |
| Mediana guiada | 5,10 s | 13,55 s | 13,55 s |
| Salto máximo de la cámara | 95,8 cm | 92,0 cm | 13,8 cm |
| Saltos de más de 27 cm | 12 | 6 | 0 |
| Lente a menos de 12 cm de la hipótesis | 54 | 186 | 0 |

Los tiempos corresponden al sector medido, que incluye la entrada y la salida. El paso de 0,35 m/s y el rápido de 0,65 m/s permiten examinar el ajuste de las botas. Aplicarlos indistintamente a toda la partida retrasaría cada guía. Para probarlos se conservan las copias externas.

El anticipo inicial reduce el salto máximo en 54.769 instantes a ritmo ordinario, de 1,766 m a 0,250 m. Aumenta de 4.428 a 4.457 los instantes de encuadre sin Elvira y acorta de 2,80 m a 1,99 m la mediana de la separación respecto a la referencia corporal. En 96.372 instantes con el paso de estudio el pico pasa de 1,736 m a 0,204 m. Esta pérdida de encuadre motivó el segundo estudio de cámara.

## Qué se conserva al volver

[Continuidad.json](Continuidad.json) registra **1.165 estados** y seis aperturas por estado. Cada copia carga el guardado y después carga su propio resultado. Se cotejan personajes, resolución de la misión, bultos, trayectoria, impulso, posición, cota de ambos actores y las cuatro combinaciones de capas.

* De 2.520 colocaciones sintéticas junto a la zona alta se admiten 967 con la geometría del plano 10. Se comprueban 283 a pie, 424 situando la mula y 260 con el ramal. De ellas, 484 conservan un seguimiento en marcha.
* Se añaden las [nueve partidas de Los dos sacos](../../../Pruebas/Mision/Partidas), con las dos selecciones de ciudad, para un guardado sin número de plano y los planos 1 a 10. Son 198 estados de relato. En dos cambios al Catastro de base se retira una ronda incompatible de Lope, igual que en el motor de referencia.
* Las 6.990 aperturas y 13.980 selecciones de capas completan la prueba sin diferencias entre copias. Son pruebas en Node de los métodos reales del prototipo. Ningún almacenamiento de navegador se sustituye.

El resultado permite cambiar el movimiento sin introducir un nuevo plano de partida. La geometría de los pretiles altos y la anchura de las escaleras exigen pruebas distintas.

## Cómo repetir la primera prueba

Usar desde esta carpeta el entorno de [REPETIR.md](REPETIR.md). Los JSON guardan las firmas de los motores concretos. Al probar otra revisión, comparar los resultados y las firmas por separado. Un cambio posterior del mando o de la cámara puede modificar estas cifras. Las carpetas de salida se crean vacías.

```sh
python congelar.py "$RECTA_OUT/activo"
base="$RECTA_OUT/activo"
if grep -q 'fraction=reservarLente(' "$base/PrototipoWeb/motor.js"
then
  python ensayar_lente.py "$base" "$RECTA_OUT/anterior" --retirar
  base="$RECTA_OUT/anterior"
fi
python integrar.py "$base" "$RECTA_OUT/paso" --solo-paso --opciones '{"paso":{"guarda":0.55}}'
python integrar.py "$base" "$RECTA_OUT/completo" --opciones '{"paso":{"guarda":0.55},"camara":{"guarda":0.315}}'
node medir_ritmo.mjs "$base" "$RECTA_OUT/paso" "$RECTA_OUT/completo" --guardar
node reanudar_recta.mjs "$base" "$RECTA_OUT/paso" "$RECTA_OUT/completo" --guardar
(
  export ENFOQUE='{"guarda":0.315}'
  S="$base/Arte/Subida" node comparar_camara.mjs --completo --guardar
  mv "$RECTA_OUT/Giros_recta.json" "$RECTA_OUT/Camara_P7.json"
  S="$RECTA_OUT/paso/Arte/Subida" node comparar_camara.mjs --completo --guardar
  mv "$RECTA_OUT/Giros_recta.json" "$RECTA_OUT/Camara_Paso.json"
)
```
