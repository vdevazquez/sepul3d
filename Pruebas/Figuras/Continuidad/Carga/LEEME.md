# El peso del ramal

En la partida [05](05.json), el primer saco está en el horno y el segundo sigue en el lado derecho de la albarda. En la [vista lateral](Vista/Derecha_088_B.jpg) se lee su sello. La [vista trasera](Vista/Marcha_194_B.jpg) oculta parte del saco tras la grupa. El gesto se revisa en ambas cámaras. La variante de dos sacos repone el primero sobre la mula para comparar los volúmenes y conserva la posición de salida. Esta copia sintética carece de valor como partida de misión.

| Acción | AM original | Ensayo del ramal |
|---|---|---|
| Aflojar el nudo al paso | [195](Vista/Marcha_195_A.jpg) | [Antes](Vista/Marcha_194_B.jpg), [al soltar](Vista/Marcha_195_B.jpg) y [caída](Vista/Marcha_212_B.jpg) |
| Soltar en reposo | [90](Vista/Derecha_090_A.jpg) | [90](Vista/Derecha_090_B.jpg) y [106](Vista/Derecha_106_B.jpg) |
| Dejar pender el cabo | [129](Vista/Derecha_129_A.jpg) | [129](Vista/Derecha_129_B.jpg) |
| Volver a tomarlo | | [Antes](Vista/Derecha_149_B.jpg), [toma](Vista/Derecha_150_B.jpg), [reacción](Vista/Derecha_159_B.jpg) y [tensión](Vista/Derecha_172_B.jpg) |

Las quince imágenes proceden de una misma página AM de 1280 × 720 con el módulo propuesto conectado en memoria al dibujo de la serie B. Las tomas de perfil usan una órbita manual y esperan 90 tics antes de soltar y 150 antes de retomar. El control numérico en reposo lo hace en los tics 60 y 113. Un tic equivale a 1/60 s. La página AN2 incorpora el mismo módulo de cuerda. La [verificación del encuadre](../LEEME.md) incluye dos capturas independientes de esa página.

## Qué pasa al soltar

Mientras Elvira sujeta el ramal, los diez tramos forman una curva entre la palma y la anilla. Al separarse la mano de la cabezada disminuye la flecha. La reacción del brazo dura 216 ms al soltar y 237 ms al tomar. La cabeza conserva el impulso vertical durante los primeros 167 ms. Al soltar, nueve tramos heredan la forma anterior y caen con la anilla como único extremo fijo. La integración de Verlet divide cada actualización en intervalos de hasta 1/120 s. Aplica gravedad de 9,81 m/s², amortiguación, siete correcciones de longitud y una cota de contacto extraída del suelo de las pisadas.

| Acción con S2 | Mano anterior | Mano nueva | Anilla anterior | Anilla nueva |
|---|---:|---:|---:|---:|
| Soltar al paso | 143,0 mm | 25,9 mm | 79,4 mm | 37,7 mm |
| Soltar en reposo | 123,4 mm | 0,056 mm | 11,1 mm | 1,15 mm |
| Tomar en reposo | 128,2 mm | 0,002 mm | 18,4 mm | 1,16 mm |

Son desplazamientos en el tic de la acción, con el movimiento del personaje incluido. Durante la suelta al paso, la longitud dibujada pasó de 1,133 a 1,132 m. La superficie potencial de cuerda pasó de 412 a 464 píxeles. Con el sistema anterior pasaba de 436 a cero. Se usa una malla de medida de 640 × 360, multiplicando por cuatro las muestras visibles. Solo se considera la profundidad del ramal y los dos personajes animados.

Los controles comparan [Base](Base.json) con [Gesto3](Gesto3.json). [Gesto](Gesto.json) y [Gesto2](Gesto2.json) son registros de alternativas descartadas. La segunda conservaba demasiados puntos del cabo al volver a tomarlo. El trazado pasaba de 1,017 m a 2,205 m en una imagen. La longitud al tomar en Gesto3 resultó de 1,082 m.

## Contacto y límites

[Contactos](Contactos.json) registra 24 ensayos y 63 acciones válidas. Se repiten reposo, toma rápida, marcha, puerta en ambos sentidos y arranque del Trigo. Los dibujos avanzan cada uno, dos o cinco tics de simulación. En 20.922 tics del controlador se revisan 2.644 poses de las ventanas de acción, con 15.864 transformaciones de botas y cascos idénticas en A y B, y 465 eventos de pisada coincidentes. Sin avanzar el reloj, un dibujo repetido deja intactas las matrices comprobadas. El error numérico de extremos y uniones fue inferior a 10⁻⁹ m. En 325.403 puntos de la línea central, la distancia vertical mínima al suelo fue 21,03 mm. El radio del ramal es 12 mm.

La igualdad de pisadas demuestra que el gesto de la cuerda conserva la cinemática de referencia. Se identificaron por separado deslizamientos al girar y cruces de cascos en esa referencia. Su corrección se evalúa en [Carpo](../Carpo/LEEME.md). Tampoco se modelan los dedos cerrando el nudo, la fuerza sobre el animal ni el roce de cuerda con los muros. La unión a la mano se establece al recibir la orden. El cabo libre puede cambiar de posición al retomarlo y la curva se va tensando después. La caída se reinicia tras una pausa de simulación mayor de 240 ms entre dibujos, al reconstruir el mundo o al volver de fuera de campo. Se guarda el estado lógico del ramal, sin almacenar los puntos de caída.

## Repetición

Desde `Pruebas/Figuras` con Node 24, dependencias de `PrototipoWeb` y Python 3.

```bash
MOTOR=Continuidad/AM4/motor.js.txt SERIE=Base node --import ./Continuidad/fijar.mjs Continuidad/Carga/banco.mjs
MOTOR=Continuidad/AM4/motor.js.txt PROPUESTA=1 SERIE=Gesto3 node --import ./Continuidad/fijar.mjs Continuidad/Carga/banco.mjs
MOTOR=Continuidad/AM4/motor.js.txt node --import ./Continuidad/fijar.mjs Continuidad/Carga/contactos.mjs
python -B Continuidad/Carga/comprobar.py
```

La reconstrucción de las fotos originales requiere Chromium, Playwright y el HTML histórico AM con la huella guardada en [tomas](Vista/tomas.json). Si se conserva esa página puede ejecutarse `JUEGO=/ruta/a/JuegoAM.html SERIE=Repeticion python -B Continuidad/Carga/tomas.py`. El guion verifica la huella para impedir una doble aplicación sobre una versión que ya tenga el gesto.
