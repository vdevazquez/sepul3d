# Dos calzadas y un pretil de Fernán González

El primer control encontró que una figura podía pasar de la calle alta al patio bajo en pocos pasos. El [estudio de campo y cartografía](../../../Arte/Referencias/Fernan/LEEME.md) identifica un pretil y un recinto. La versión 9 del plano de laboratorio distingue ocho huellas consecutivas de obra y una novena para la parcela privada. Se conserva la pendiente de cada calle. Toda cifra de esta página proviene de la geometría de ensayo.

Las coordenadas en planta son metros del sistema local del proyecto, con origen en E 437250 y N 4572050 de ETRS89 / UTM 30N. Las cotas locales van referidas a 900 m. Los PK de esta página miden longitud en planta desde el primer punto de cada eje de OpenStreetMap. El signo de los desplazamientos laterales se refiere al avance con PK creciente. El signo positivo indica la derecha.

## Reabrir un guardado

El motor comprueba si las dos raíces, la cabeza, la grupa, la carga o la cuerda unida atravesarían las huellas añadidas. [recuperarFernan.js](../../../PrototipoWeb/recuperarFernan.js) solo interviene en esas posiciones antiguas. Busca primero una solución cercana en el mismo lado que deje libre el primer paso. Si hay ramal, comprueba las dos posiciones juntas y el alcance. El coste incorpora distancia horizontal, diferencia de cota y lado del muro. Las ubicaciones auxiliares sirven solo para esa corrección.

Se usaron dos puntos del ensayo previo de flanco, 26 estados de giro y posiciones de estrés generadas a intervalos de 25 cm. La serie se ha filtrado con el plano anterior reconstruido localmente. No es una muestra de uso habitual. En los 3.611 casos del [banco](Casos.json) se recolocan 2.890 pares, 1.847 de ellos con el ramal sujeto. Los 721 restantes conservan sus posiciones. Ningún par conserva un solape de los comprobados con el nuevo cierre, falla al cargar o se mueve por segunda vez al abrir de nuevo el estado adaptado. Las nueve partidas de ejemplo conservan tanto las posiciones como el estado narrativo.

El [control de cotas](Alturas.json) compara en cada extremo la antigua retícula de 0,50 m en la posición inicial y la rasante actual en la posición corregida. Antes de recolocar las figuras se aprecia una diferencia de más de dos metros entre la cartografía antigua y la nueva en 17 de las posiciones originales, sin cambiar de coordenadas. Tras moverlas a un lugar válido, en 355 de las reposiciones el cambio de cota supera dos metros para al menos una figura. El peor cambio horizontal alcanza 4,00 m en Elvira y 4,03 m en la mula. Son casos forzados en los que el estado inicial situaba al grupo dentro del nuevo cierre o repartido entre niveles. El cambio ocurre al cargar. El desplazamiento no es una transición jugable entre las dos cotas.

En 85 estados sintéticos el desnivel entre las figuras supera el 48 % de su separación horizontal. Ninguno invade las huellas nuevas y ninguno se ha desplazado. Estos casos ilustran el límite del arreglo local. [Migracion.json](Migracion.json) conserva esas trazas y [candidatos.mjs](candidatos.mjs) permite extraer una copia de las dos listas de posiciones válidas para el control portátil de Unreal.

## Pasar, dar media vuelta y volver

El [ensayo transversal](Cruces.json) repite las 990 combinaciones del banco anterior, donde se completaban indebidamente 605. Ahora 495 comienzan dentro del nuevo obstáculo. Se separan de las otras 495, con origen libre. Ninguna de estas últimas atraviesa el cierre. Los dos controles longitudinales completan sus 60 intentos. La calle alta usa el eje 292739207. Entre los PK 56,57 y 62,50, el centro cartográfico llega a menos de 0,57 m del pretil. El eje inferior 292739247 queda libre.

Tras el [muestreo cada cuatro centímetros](Bandas.json) se ensayaron cinco corredores en ambos sentidos. Cada caso se repitió a 30, 60 y 120 Hz con el saco S2 y una parada de un segundo antes de invertir la marcha. Los [60 recorridos](Giros.json) terminan, 30 tras una media vuelta. La referencia de aceptación es una distancia longitudinal de menos de 12 cm al extremo, coherente con la tolerancia de parada del controlador.

| Eje y margen ensayado | Pie frente a muro | Centro de la mula con su radio descontado | Cápsulas de cabeza, grupa o carga |
| --- | ---: | ---: | ---: |
| Alto a 1,10 m hacia el SO | 15,10 cm | 0,01 cm | Menos de 0,01 cm |
| Alto a 1,20 m hacia el SO | 15,96 cm | 6,19 cm | 3,70 cm |
| **Alto a 1,30 m hacia el SO** | **17,01 cm** | **12,74 cm** | **10,26 cm** |
| Bajo por el eje | 34,01 cm | 86,08 cm | 23,00 cm |
| **Bajo a 0,60 m hacia el SO** | **55,58 cm** | **26,08 cm** | **23,58 cm** |

En el eje alto se conserva el desvío hasta el PK 66 y se vuelve progresivamente al centro en el PK 71. El tramo comienza en el PK 54, termina en el 74 y mide 21,01145 m por la guía. En el bajo se usa un desplazamiento constante entre los PK 23 y 38. La guía mide 15 m. En la media vuelta del eje bajo sin desvío, Elvira llega a una pendiente instantánea del 182,5 % en el margen de una parcela con cierre y vegetación, cerca de (−23,97, 79,51). La [prueba de opciones](Tanteo.json) aconseja apartarse del margen. Con el desvío elegido el máximo instantáneo de Elvira baja al 27,5 %. El cociente usa el salto absoluto de cota entre dos tics dividido por el desplazamiento en planta cuando supera 1 mm. No representa la pendiente media de la calle.

[guia.mjs](guia.mjs) contiene las dos funciones empleadas en el ensayo. No modifica los ejes originales. Los estados de aproximación en ambos sentidos y las 24 idas y vueltas seleccionadas se conservan en [Guias.json](Guias.json). Las guías se pasan directamente a `startWalk`. En cada tic se llama a `step(dt)` y una vez a `camera(dt)`. Cuando termina la ida se mantienen los tics un segundo sin entrada y se repite con signo opuesto. En la vuelta no se reinicia ninguna posición ni cámara. Esta prueba mide colisiones del controlador. El detalle de cada pliegue de los sacos y la visibilidad de los distintos modos de cámara requieren controles de dibujo aparte.

## Reproducción desde esta carpeta con Node 24

```sh
node migrar.mjs
node candidatos.mjs
node alturas.mjs
node cruzar.mjs
node bandas.mjs
TANTEO=1 node giro.mjs
node giro.mjs
GUIAS=1 node giro.mjs
```

La última orden coteja cada coordenada de las guías con el corredor construido de forma independiente y repite las 24 marchas. Se exige coincidencia de las magnitudes registradas a siete decimales. El registro de fuentes se verifica antes de escribir resultados.

Obra derivada de la altimetría PNOA y de © OpenStreetMap contributors bajo ODbL 1.0. Véanse [fuentes y licencias del proyecto](../../../Docs/Fuentes.md).
