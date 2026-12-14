# La espera ante el puesto de Inés

Los vecinos de la cola son personajes ficticios de «Los dos sacos». Las decisiones de Elvira determinan el número de personas y de hogazas. Las siete figuras mantienen los centros de giro y los obstáculos del juego. La primera mira hacia Inés. Las demás se orientan por la posición de quien las precede y varían el ángulo de espera.

| Orden desde el puesto | Gesto en reposo |
| --- | --- |
| 1 | Sostiene una bolsa pequeña y mira al mostrador |
| 2 | Espera con una cesta de dos asas |
| 3 | Sujeta un paño atado |
| 4 | Se cruza de brazos |
| 5 | Descansa la mano sobre el cinto |
| 6 | Lleva un cesto por el asa |
| 7 | Espera con ambas manos a la espalda |

Las cestas están vacías. Los objetos de la fila no cuentan como pan entregado ni como indicios en la partida. Los tocados, las tonalidades, las bolsas y los gestos son propuestas de dirección artística. No documentan personas concretas del año 1300.

La mirada, la respiración, la postura de la mano y el balanceo del tronco siguen el tiempo del mundo. Las dos articulaciones de cada brazo conservan su longitud. Los pies leen la misma cara del suelo que muestra Three.js. El paño se ajusta al gesto de reposo una vez. La geometría no simula fibras, viento ni pliegues dinámicos.

## Qué miden los ensayos

Cada amanecer se abre desde Ajustes mediante la importación del JSON de la misión. Se contrasta el estado de la copia, las raíces de la cola, el número de hogazas visible y lo que responde Inés. En la rama del silencio se mira también en primera persona, con la cámara suave, unos segundos después y tras cargar de nuevo.

El banco de geometría comprueba los índices de cada malla y sigue los apoyos y las miradas. La distancia al objeto se expresa en radios del elipsoide de la palma. Un valor de uno describe el primer contacto. Los valores menores confirman que el objeto entra en el volumen de la mano. No miden la presión de los dedos.

El ensayo de proximidad coloca a Elvira en los puntos libres del borde de la cápsula de un cliente. Cuenta intersecciones entre triángulos por pareja de piezas. Un roce de tela no implica que dos centros de colisión se crucen. Las posiciones de estrés son instantáneas e independientes.

El ráster y los recuentos de llamadas de dibujo proceden del visor de referencia. Las cargas GLB contienen las poses estáticas en el terreno del puesto. El índice de cada integrante sigue su posición en la fila y cada vértice se ha expresado en coordenadas locales del pivote.

## [Comparar las capturas originales](Comparar.html)

Abre el archivo con las carpetas vecinas en su sitio. Desplaza el separador para comparar la misma toma en dos versiones del visor. El selector cambia de rama, de cámara o de la plaza al estudio. La toma «cinco segundos después» avanza 317 tics a 60 Hz sin entrada de movimiento. La prueba ejecuta la conversación con Inés mediante la tecla E y comprueba cuántas personas y hogazas anuncia.

| Partida | Vecinos | Hogazas visibles | Imagen |
| --- | ---: | ---: | --- |
| 07, resolución pública | 1 | 14 | [Vista desde la plaza](CalleH/07.jpg) |
| 08, resolución privada | 2 | 12 | [Vista desde la plaza](CalleH/08.jpg) |
| 09, silencio | 7 | 3 | [Plaza](CalleH/09.jpg) · [Primera persona](CalleH/09_primera.jpg) · [Cámara suave](CalleH/09_suave.jpg) |
| Reparación del tercer día | 4 | 8 | [Vista desde la plaza](CalleH/10.jpg) |

Las capturas de `CalleH05` proceden del montaje anterior. Las de `CalleH` corresponden al candidato H previo al ajuste de las suelas en la Subida El Salvador. Ambos incluyen el casco urbano de su montaje. Las sumas SHA-256, la cámara y el número de dibujos y triángulos de cada captura figuran en los dos archivos `Calle.json`. La rama 09 conserva posición, encuadre y recuentos al cargarla de nuevo. El control permite la migración del número del plano guardado y exige igualdad en el resto de los datos.

En [estudio](MesaH/frente.jpg) las siete figuras suman 25.139 vértices y 39.500 triángulos. Al añadir el suelo del ensayo se obtienen 39.502 triángulos y 90 llamadas, frente a 37.770 y 86 en la [fila anterior](MesaH/original.jpg). La diferencia aislada es de 1.732 triángulos y 4 llamadas. El cambio total en la cámara de la plaza incluye otras revisiones del casco. Estos recuentos miden geometría y llamadas. El rendimiento por segundo del juego se mide aparte.

## Contacto y límites

[ControlActual.json](ControlActual.json) compara 1.081 instantes por vecino, incluidos los extremos de 18 segundos a 60 Hz. Las matrices de las 14 botas permanecen fijas y repetir la pose en una pausa deja la geometría intacta. Cada 15 tics se comprueban las mangas y antebrazos contra la pieza exterior del manto, la palma contra el objeto y la caja de cada figura contra las de sus vecinas. El hueco mínimo entre cajas contiguas es 18,1 cm. En esas muestras no se detectan cruces del manto con los brazos. Las pruebas del candidato H y de los módulos activos coinciden al apartar la firma de `figuras.js` que cambia por las suelas en la Subida.

[AnilloH.json](AnilloH.json) contiene el ensayo de límite físico. En 608 posiciones admitidas por los obstáculos, 239 tienen alguna intersección de malla, frente a 249 antes. En 33 aparece uno de los artículos incorporados. Es posible rozar a la vez una prenda y una cesta. Por eso no se suman estas categorías. Los ajustes de silueta reducen el total, pero siguen atravesándose telas y manos cuando se obliga a Elvira a permanecer junto al límite de colisión.

## El paso de Beltrán

En el primer puesto de la cola, la función opcional `pasoLateral` mueve las piernas de Beltrán cuando hay que dejar paso a un saco. La posición de las botas se expresa en metros sobre sus huellas de reposo. Los dos desplazamientos de cada pie siguen los ejes locales X hacia la derecha y Z hacia atrás. El tercer valor es la altura de despegue. Se indica primero la bota izquierda. El trabajo de brazos y la bolsa siguen la misma pose de espera. La siguiente llamada ordinaria a `animate` restituye el apoyo sin desvío.

[Prueba de articulación](PasoLateral.json) sobre el suelo del puesto, posición de la partida 09. Se ensayan desplazamientos de 44, 52 y 60 cm hacia la derecha y de vuelta. Cada trayectoria tiene 121 muestras con doble repetición y reloj de misión congelado. La diferencia vertical entre la muestra más baja del contorno de la suela y la elevación prevista es inferior a 0,0001 mm. La mano se mantiene en el pivote de sujeción de la bolsa. Se verifica también el cierre de la articulación del tobillo y el retorno exacto de las matrices. Los tiempos y desplazamientos de este ensayo aíslan el esqueleto. El recorrido que elige la descarga y sus obstáculos se prueban en la escena.

## Archivos para Unreal

Cada archivo `GLB/filaN.glb` contiene una malla con las transformaciones aplicadas, color por vértice, altura en Y y frente en −Z. Las unidades son metros. [Fila.json](GLB/Fila.json) guarda las raíces, los rumbos y las firmas. El orden va de 0 junto al puesto a 6 al final. La pose se toma de la rama del silencio en las coordenadas del puesto. Trasladar esos modelos a otra rasante requeriría volver a ajustar las botas.

Cada `GLB/filaN.json` conserva 120 poses a 10 Hz en un ciclo de 12 segundos con velocidad cero. Se mezclan las articulaciones locales durante los tres últimos segundos para cerrar el gesto. La prenda se agrupa por secciones y, en los cinco anillos inferiores, por arcos. El [control de los ciclos](Ciclos.json) recoge el desplazamiento con una saya rígida, de hasta 22,22 mm, y el error del ajuste por secciones, inferior a 0,388 mm. Hay 285 intervalos disjuntos entre las siete figuras. Se comprueba el cierre y la coincidencia de la pose de origen con cada malla. El control numérico portátil de C++ y el visor web son distintos de una ejecución del editor de Unreal.

## Repetición desde esta carpeta

Se usaron Node 24, Three.js r170, esbuild, Python 3, Playwright y Chromium. La ruta de la última línea debe apuntar al HTML completo del visor que se desea comprobar. Los dos exportadores escriben en `GLB`. Para conservar un paquete previo, ejecútalos en una copia del proyecto.

```sh
node formas.mjs
node pasoLateral.mjs
node anillo.mjs
node exportar.mjs
node ciclos.mjs
node mesa.mjs
python mesa.py
python comprobar.py
python calle.py ../../../PrototipoWeb/Jugar.html
```

El comparador necesita solo los JPEG y el HTML. Los controles sobre el juego necesitan el proyecto. Las imágenes originales conservan las fuentes geográficas del [registro de licencias](../../../Docs/Fuentes.md).
