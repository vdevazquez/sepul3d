# El encuadre de la mula al tomar y soltar el ramal

El fallo original se reproduce en la primera serie Z1. En el cuadro 16 se ve la mula delante de la arriera. En el 17 desaparece entera. Sigue dentro de campo y vuelve a verse en el 30. Tras soltarla vuelve a desaparecer de golpe en el 1424. En las imágenes de [referencia](Referencia) se conserva la transición original. En [AM](AM) se ve el resultado de anticipar el movimiento de cámara.

| Instante del guion | Cuadros | Capturas Z1 | Capturas AM |
|---|---|---|---|
| Antes de tomarla | 16 y 17 | [16](Referencia/f000016.jpg) y [17](Referencia/f000017.jpg) | [16](AM/tercera_0016.jpg) y [17](AM/tercera_0017.jpg) |
| Tomada | 29 y 30 | [29](Referencia/f000029.jpg) y [30](Referencia/f000030.jpg) | [29](AM/tercera_0029.jpg) y [30](AM/tercera_0030.jpg) |
| Tras aflojar el nudo | 1423 y 1424 | [1423](Referencia/f001423.jpg) y [1424](Referencia/f001424.jpg) | [1423](AM/tercera_1423.jpg) y [1424](AM/tercera_1424.jpg) |
| La mula sale por el borde inferior | 1446, 1450 y 1453 | | [1446](AM/tercera_1446.jpg), [1450](AM/tercera_1450.jpg) y [1453](AM/tercera_1453.jpg) |

Los números parten de cero. Cada cuadro dura 1/30 s. Los JPEG de referencia proceden del rodaje original. Las capturas AM se extraen de la propia página a 1280 × 720 sin cambiar la escala ni el ángulo de la ruta.

## Resultados

Se repitió el guion de calle de `Pruebas/reproducir.js`, con dos pasos de mundo por imagen. Se toma el ramal a los 0,917 s y se suelta a los 47,000 s. Se gira la cámara manualmente entre los 48 y los 50 s. Las cuatro versiones terminan en 6.447 pasos de simulación, 107,45 s y 186,922 m sobre el eje. En este recorrido la albarda va vacía. La [prueba de carga](Carga) se hace por separado.

La tabla muestra los cuadros con la mula oculta pese a tener superficie proyectada y el mayor salto de superficie de la mula entre dos cuadros seguidos. Los saltos se expresan en puntos porcentuales de pantalla, considerando la oclusión mutua con Elvira.

| Página y modo | Cuadros ocultos al tomar | Cuadros ocultos al soltar | Salto al tomar | Salto al soltar |
|---|---:|---:|---:|---:|
| Z1, tercera | 13 | 24 | 10,471 | 5,903 |
| AL, tercera | 0 | 0 | 0,661 | 0,678 |
| AL, suave | 0 | 3 | 0,676 | 2,224 |
| AM, tercera | 0 | 0 | 0,251 | 0,290 |
| AM, suave | 0 | 0 | 0,323 | 0,287 |
| AM, primera | 0 | 0 | 0 | 0 |
| AN2, tercera | 0 | 0 | 0,251 | 0,290 |
| AN2, suave | 0 | 0 | 0,323 | 0,287 |
| AN2, primera | 0 | 0 | 0 | 0 |

En Z1 el corte en planta de 1,28 m bastaba para ocultar al animal. Cuando la distancia horizontal del ojo al centro de la mula pasó de 1,295 m a 1,276 m, se perdieron de golpe 10,47 puntos. En AL se tiene en cuenta también el alto del ojo respecto del suelo y la cercanía de la cabeza animada. En cámara suave aún se perdían 2,224 puntos de un cuadro a otro al soltar.

AM empieza con la cámara ya apartada si hay una mula junto al ojo. En marcha asistida ralentiza el giro horizontal hasta 0,75 rad/s cerca de esa interposición y conserva la prioridad del giro manual. Sostiene un encuadre alto tras soltar mientras la mula cruza el borde inferior. En la serie AM, tercera persona, la mula ocupa el 5,40 % del cuadro 1423, el 5,19 % del 1424, el 1,00 % del 1446 y el 0,10 % del 1450. En el 1453 ya ha salido del encuadre. El grupo de escena se mantiene activo hasta el corte por lejanía del cuadro 2155.

Queda un solape breve con la oreja en el arranque. El [cuadro 6](AM/tercera_0006.jpg) muestra el máximo de AM en tercera, un 3,62 % de la proyección del conjunto de cabeza y tocado de Elvira, frente al 75,35 % de Z1. No equivale a cubrir ese porcentaje del rostro anatómico. En primera persona el ojo mira hacia delante y la mula queda detrás en las dos ventanas. Esta prueba no certifica todas las órbitas manuales.

AN2 incorpora la caída del ramal y el nuevo recorrido de llegada. Las capturas [17](AN2/tercera_0017.jpg) y [1424](AN2/tercera_1424.jpg) conservan las vistas que presentaron los dos cortes iniciales en Z1. Las cifras de AN2 corresponden al guion de contraste que sitúa la mula en el metro 8,24. El arranque desde Los Fueros se estudia por separado. En [Carga](Carga/LEEME.md) se comparan los gestos al soltar y al volver a tomar la cuerda con el segundo saco en la albarda. [Carpo](Carpo/LEEME.md) examina la postura y las pisadas de la mula.

## Medición y controles

Se registraron 3.224 cuadros por modo. En todos se anotan visibilidad, sombra, toma del ramal, brazo de cámara y distancia al animal. El análisis geométrico se concentra en los cuadros 0 a 88, 1365 a 1530 y cualquier paso a menos de 1,60 m en planta. `medir.js` recorta los triángulos con el plano próximo, proyecta la malla animada y resuelve profundidad inversa en una cuadrícula auxiliar de 640 × 360. El área es una estimación potencial. Se ignoran edificios, otros actores, interfaz, transparencia, filtrado y antialiasing. La primera persona se evalúa con el avatar oculto como en la propia página.

Las pruebas no miden rendimiento. En Chromium se omite la salida de color salvo para las capturas. En Node se usan los mismos métodos de mundo, cámara, pisadas y dibujo de figuras sin WebGL. El segundo y tercer modo de la página reutilizan la misma compañía de actores tras restaurar el mundo. Al repetir exactamente esa secuencia en Node, las nueve series AL, AM y AN2 coinciden byte a byte con las del navegador. Las copias `Inicial`, `Reanudada` e `Integrada` conservan ese contraste. En `Base` y `AM4` cada modo comienza con actores nuevos. Por ello la fase de animación en los primeros cuadros suaves puede variar ligeramente.

El primer candidato evita el corte de visibilidad. AM2 aparta la cámara desde el cuadro cero, pero el desplazamiento del ojo crece hasta 29,7 cm por imagen. AM3 lo limita a 13,8 cm en tercera, a costa de depender del intervalo de redibujo. Se descartó porque con cinco pasos entre dibujos o sin dibujar cambiaba el rumbo hasta 1,26°. AM4 calcula esa influencia directamente con las posiciones y la orientación del mundo y es el motor probado en la página AM. En `AM4/Cadencia.json` se comprueba la misma huella de posiciones, orientaciones y velocidades con cámara cada uno, dos o cinco pasos, incluyendo suave, primera persona y una ejecución sin cámara. Se comprueba por separado la respuesta manual al giro.

Las huellas completas de cada HTML y de los JPEG están en los archivos `registro.json`. Las páginas históricas Z1 y AL pueden no formar parte de la entrega. La escena y los motores de control se guardan como texto dentro de esta carpeta para repetir los controles de Node sin sustituir el código del juego.

## Repetición

Ejecutar desde `Pruebas/Figuras` con Node 24, dependencias instaladas en `PrototipoWeb` y Python 3. El control de navegador necesita Playwright y Chromium. El servidor de la prueba intercepta las solicitudes dentro del propio navegador. Para una compilación nueva hay que indicar la ruta real del HTML y usar otro nombre de serie.

```bash
python -B Continuidad/resumen.py
python -B Continuidad/comprobar.py
MOTOR=Continuidad/AM4/motor.js.txt SERIE=Repetida CONTINUA=1 node --import ./Continuidad/fijar.mjs Continuidad/banco.mjs
ESCENA=AN2 MOTOR=Continuidad/AN2/motor.js.txt SERIE=RepetidaAN2 CONTINUA=1 node --import ./Continuidad/fijar.mjs Continuidad/banco.mjs
MOTOR=Continuidad/AM4/motor.js.txt SERIE=Repetida node --import ./Continuidad/fijar.mjs Continuidad/cadencia.mjs
JUEGO=/ruta/a/Jugar.html SERIE=Nueva FOTOS=0,6,16,17,29,30,1423,1424,1446,1450,1453 python -B Continuidad/control.py
python -B Continuidad/resumen.py Z1 AL AM AN2 Nueva
```

Para reproducir `Inicial` con la versión AL se añade `SINREINICIO=1` a `CONTINUA=1` y se sustituye el motor de prueba por `Continuidad/AL/motor.js.txt`. AM2 y AM3 se limitaron al primer bloque de 120 cuadros mediante `HASTA=90`. Las variantes de giro del estudio inicial se obtienen con `MOTOR=Continuidad/Muestreo.js.txt node --import ./Continuidad/fijar.mjs Continuidad/buscar.mjs`. `Muestreo.txt` contiene los parámetros de brazo, hombro, velocidad angular y ganancia, el indicador de cámara suave, los máximos de interposición con cabeza y cuerpo, el desplazamiento máximo de cámara en metros, el mayor salto de área, el máximo de pantalla y los recortes de visibilidad. Ese barrido exploratorio usa 26 cuadros a menor resolución.

## Pista de trigo y conducción con carga

La [prueba de llegada](Hilo/LEEME.md) complementa la de cámara con la salida de grano del remiendo, el contacto con la cabeza, el [giro junto a fachadas](Hilo/Flanco/LEEME.md) y la [continuidad del ramal](Hilo/Flanco/Cordon/LEEME.md).
