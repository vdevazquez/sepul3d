# Cruces en la Barbacana

El guion alternativo mantiene el mismo reloj de calle. La cámara busca el antiguo recinto durante la marcha. Elvira retiene el ramal durante los dos cruces de peatones. Después lo suelta, lo recupera y vuelve a dejarlo.

Para la visibilidad se proyecta primero a Elvira, después a la mula y, por último, a cada caminante. La profundidad se interpola sobre cada triángulo. El porcentaje de la cara que oculta el animal usa como denominador la cara de Elvira visible en solitario. El porcentaje del animal oculto por el caminante se calcula respecto a la parte de la mula que ya se veía junto a Elvira. Un valor de cien en el borde del encuadre puede corresponder a muy pocos píxeles. Conviene leer también la fracción del fotograma ocupada por la figura.

La comparación adicional en la calle conserva todos los elementos del juego, el punto de vista y el mapa de sombras del fotograma. Un segundo dibujo prescinde únicamente del grupo animado de la mula. Se cuentan píxeles con diferencia máxima de canal de al menos dos unidades sobre 255 y, por separado, de al menos nueve. Las zonas con colores iguales pueden pasar inadvertidas. Es una estimación de lectura efectiva, con el entorno completo.

Los contactos se estudian en tres pasos. Los discos y las cápsulas comprueban el espacio reservado al cuerpo. El perfil de cada malla se contrasta con los cilindros de los personajes y con las caras de los muros. Por último se buscan cortes entre los triángulos de las dos figuras en la pose de dibujo. Una holgura negativa de la envolvente no basta para probar un cruce entre las dos mallas.

La prueba del cordón emplea los ejes de los cilindros visibles. Se apartan los contactos de fijación hasta 57 mm de la anilla y, cuando está sujeto, hasta 82 mm del agarre. El control del suelo usa el radio exterior de 12 mm. El salto del cordón entre dos vistas se estima muestreando cada lado de ambas poligonales a intervalos de 2 cm como máximo y midiendo hasta el segmento rival más próximo. No se ha introducido una colisión física con los dedos.

## Soltar y recuperar

En el guion de prueba Elvira suelta el ramal a los 51,000 s y lo recoge 15 tics después. La primera imagen de la vuelta al agarre queda en los 51,267 s, al dibujar a 30 Hz. Con el montaje H05 el extremo cambiaba de lugar 86,05 cm entre dibujos y la mayor distancia entre curvas era 73,08 cm. Retrasar la toma a 30 tics elevaba el primer salto a 1,82 m. Con 34 tics todavía quedaban las figuras a unos 3,18 m. Más allá del alcance reglado deja de admitirse la orden.

La propuesta D deja pasar el cabo por la mano hasta 0,36 s al soltarlo andando, con la mula detrás y sin pared inmediata. La separación empieza gradualmente. Si la orden se invierte antes de terminar, se retoma la misma curva. En puertas, contra un muro o en parado la prueba conserva la caída desde la posición previa. Es una solución para la maniobra breve. Una nueva toma cuando la cuerda ya ha caído todavía puede presentar un salto. La animación no decide la validez de la orden.

| Ensayo a 30 Hz | Primera suelta | Recuperación | Segunda suelta |
| --- | ---: | ---: | ---: |
| [Referencia de H05](Referencia/Demora15.json) | 21,54 cm | 86,05 cm | 19,02 cm |
| [D con la mirada ampliada](V2D/Demora15.json) | 5,47 cm | 5,91 cm | 6,08 cm |

Las cantidades son distancias entre posiciones del extremo libre antes y después de cada cambio, incluida la marcha. [Larga](Larga/Calle/tercera/1538.jpg) documenta el juego anterior. [V2](V2/Calle/tercera/1538.jpg) documenta la prueba visual A con la mirada ampliada. Se descartó A porque provocaba nuevos roces cerca de las paredes. La variante D limita el gesto a terreno libre. Coincide con el resultado de A en esta recuperación concreta. Las capturas de A se mantienen como referencia de proceso. La comprobación del código definitivo de este control está en [Final/tercera.json](Final/tercera.json).

Durante los 3.224 cuadros de la sesión completa la mula pasa a más de 45 cm de los discos de los dos caminantes y a más de 30 cm según la envolvente de su testera. No se detectan intersecciones entre las mallas de los personajes en los cruces. La cuerda toca la mano de Elvira en 17 cuadros de deslizamiento, a menos de 7,6 cm del anclaje. Se registran 12.892 muestras de casco y 6.780 de bota en apoyo, sin deslizamientos detectados. El cuerpo de la mula puede tapar la mano en la proyección. Esta prueba de contacto no garantiza la lectura desde la cámara.

## Presión deliberada contra los obstáculos

Los 11 guiones ordinarios y los 32 casos forzados se cuentan por separado. Estos últimos sitúan a la pareja en 16 emplazamientos, repiten una maniobra lateral y una vuelta con tecla de suelta y toma. Los 30 y los 60 Hz son frecuencias de dibujo. La física avanza 60 veces por segundo. Las cifras cuentan cuadros con al menos un cruce del eje de la cuerda y un triángulo de alguna figura fuera de los anclajes. Un cuadro puede estar en varias categorías. Los recuentos del suelo y de las paredes son independientes.

| Plano y tipo de control | Dibujo | Cuerpo con cordón anterior | Cuerpo con D | Suelo con D | Pared con D |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plano 9, partida normal | 30 Hz | 29 / 5.455 | 48 / 5.455 | 0 | 0 |
| Plano 9, partida normal | 60 Hz | 58 / 10.913 | 96 / 10.913 | 0 | 0 |
| Plano 8, presión | 30 Hz | 1.040 / 6.400 | 1.040 / 6.400 | 93 | 59 |
| Plano 8, presión | 60 Hz | 2.215 / 12.816 | 2.215 / 12.816 | 208 | 130 |
| Plano 9, presión | 30 Hz | 1.052 / 6.400 | 1.052 / 6.400 | 2 | 59 |
| Plano 9, presión | 60 Hz | 2.153 / 12.816 | 2.153 / 12.816 | 24 | 130 |

En partida normal los 19 contactos adicionales a 30 Hz y los 38 a 60 Hz corresponden a dedos de la mano izquierda en la suelta de los guiones `ruta` y `s2`. Se conservan los contactos brutos. Al comparar la misma geometría de calle no se suma ningún cruce en los casos de presión. El [cambio de plano](../../Fernan/LEEME.md) recoloca dos de los 16 estados iniciales por el pretil de Fernán González. Por ello la serie histórica [D](D/Comparacion.json) y la [comparación final](Final/Comparacion.json) tienen distinto número de contactos. El índice `H05` aquí designa el cordón anterior ejecutado sobre el mismo plano 9 que el ensayo final.

Las firmas de 12.804 matrices de apoyo a 30 Hz y 25.626 a 60 Hz coinciden entre ambas versiones del ramal en el plano 9. Se comparan siete series de poses, incluidas la marcha con S2, retroceder, la espera y la maniobra contra una pared. La pausa no desplaza los anclajes.

## Repetición

Desde esta carpeta con Node 24, Python 3 y las dependencias del visor, se pueden ejecutar los siguientes controles. `calle.py` añade una verificación con el HTML completo en Chromium mediante Playwright. El archivo de juego debe admitir el acceso de control por `?qa=1`. La orden final de presión crea una referencia local del cordón antiguo antes de aplicar la implementación activa del proyecto.

```sh
node probar.mjs
python resumir.py Actual/tercera.json
DEMORAS=0,15,30 node probar.mjs
RAMAL=ramalH05.js.txt SERIE=Control DEMORAS=15,30 node probar.mjs
JUEGO=../../../../PrototipoWeb/Jugar.html python calle.py
FASES="H05 Actual" bash presion.sh
python comparacion.py
```

En [inicio.mjs](inicio.mjs) se comprueba la adaptación de los dos estados obligados a moverse por el pretil. Los otros catorce deben coincidir con las posiciones de partida. [probar.mjs](probar.mjs) solo intercambia módulos en memoria. Sin variables de entorno se aplica el guion `ManiobraV2.js`. Para la primera versión de la mirada se puede usar `MANIOBRA=ManiobraInicial.js`. La ubicación de las capturas y sus firmas se registran en cada `Calle/registro.json`.
