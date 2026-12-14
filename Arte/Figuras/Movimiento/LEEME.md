# Movimiento de las figuras de calle

Elvira, Lope y los caminantes de Sepúlveda comparten un modelo de paso. Cada personaje conserva su propio reloj, su pie de salida, la longitud de los miembros y un perfil de cadencia, balanceo y amplitud de brazos. El controlador mueve el centro del personaje. La figura reconstruye los apoyos con ese trayecto ya resuelto, incluso junto a una pared.

## Cómo se integra

La copia de `locomocion.js` de esta carpeta corresponde a la revisión B30. El módulo servido por el juego está en `PrototipoWeb`, junto a `figuras.js` y `geo.js`. Importa `Vector3` y `Quaternion` de Three.js y las consultas geométricas `wall` y `wallTramo`. El módulo carece de datos de captura, dependencias de red y reloj propio de presentación.

`figuras.patch` recoge el cambio de la figura H05, cuya firma SHA-256 comienza por `0b5ea78a0da9`. `integrar.mjs` permite ir y volver entre las dos revisiones de esa figura en memoria. Comprueba las firmas de los dos extremos. La propuesta ocupa un módulo aparte para que la comparación conserve las mismas mallas y el mismo motor. El cambio entra en `persona` al recibir una función de terreno. La pose de la fila, la presentación aislada de galería, el porte y los cuadrúpedos conservan sus propios procedimientos.

## Coordenadas y reloj

La raíz usa metros y el eje vertical +Y. En la orientación inicial el norte equivale a −Z. El controlador expresa el rumbo en radianes desde el norte y la raíz recibe el giro opuesto sobre Y. Cada actor obtiene de `situar` una función `suelo(x,z)` en sus ejes horizontales locales que devuelve la diferencia vertical respecto de la cota de raíz.

La llamada de calle es `actor.userData.animate(t,v,carga,ramal,suelo)`. El reloj `t` avanza en segundos de simulación. El movimiento se calcula desde la raíz y la velocidad efectiva en m/s. En Elvira conviene asignar antes `actor.userData.mando = w.mando`. Cuando existe, su aceleración filtrada en los ejes este y norte y el rumbo solicitado anticipan la inclinación y la mirada. Para los demás actores se deduce la aceleración con muestras sucesivas. Al definir `actor.userData.lab` se consultan los obstáculos de la superficie elegida. Las secuencias de laboratorio sin obstáculos pueden omitirlo.

Si se vuelve a presentar la misma raíz en el mismo instante, las botas mantienen la postura. La apertura de la mano al tomar o soltar el ramal corresponde a `ramal.js`. Un salto de reloj de 260 ms, una vuelta atrás o un traslado de 1,17 m entre dos muestras reinicia el apoyo de referencia.

## Qué hace cada paso

1. `preparar` obtiene la velocidad longitudinal y transversal, el giro, la pendiente y el peralte. Anticipa la proximidad de la puntera y el brazo a paredes y esquinas. En la subida conserva la velocidad vertical del terreno al amortiguar la pelvis.
2. `compas` alterna el apoyo y el vuelo. Al arrancar sale una pierna. Al detenerse completa el vuelo y, si los pies han quedado demasiado abiertos, recoge primero la bota más alejada. El apoyo se acorta al correr, lo que deja una fase aérea.
3. `vuelo` calcula la colocación próxima con un pronóstico corto. Las curvas cúbicas de Hermite regulan el avance, la holgura y la inclinación del zapato en la parte libre. En la inversión de rumbo se acorta el paso y la puntera gira durante el traslado. `rodear` estima el espacio de las dos suelas proyectado sobre varias direcciones antes de la comprobación geométrica de `separarBotas`.
4. `soporte` conserva la adaptación de la base al terreno. `rodar` lleva la suela sobre el talón o la punta, conservando el eje de apoyo. Vuelve a probar el contorno y las aristas cercanas. El punto de anclaje se guarda en el mundo para permitir que la raíz gire alrededor de él.
5. `cuerpo` transfiere el peso a la cadera de carga y gira el tórax en sentido contrario a la pelvis. El brazo opuesto acompaña al pie delantero. El giro de cabeza anticipa el destino. `pierna` resuelve la rodilla con dos segmentos de 401 mm antes de escalar la figura. Cerca de una pared busca el ángulo de flexión accesible sin cambiar las longitudes de los huesos.
6. La actuación puede leer `actor.userData.movimiento` al preparar la ropa, los gestos y la mirada. `impulso` expresa la participación de la marcha entre 0 y 1. `fase` recorre una zancada completa y el otro pie se desplaza medio ciclo. `muros` y `costados` contienen normales locales y la distancia al plano de apoyo, con semiespacio libre `d + nx*x + nz*z >= 0`. Son listas que se reutilizan en cada muestra.

### Contacto y sonido

En cada miembro de `actor.userData.apoyos`, `userData.despeje` expresa la separación solicitada al terreno. Es cero durante el apoyo, incluso al rodar. `vuelo` distingue también la rodadura de la planta inmóvil. `bisagra` vale 0 cuando la bota descansa plana, 0,092 m al pivotar sobre el tacón y −0,184 m al pasar a la punta. El origen visual de la bota se mueve alrededor de ese eje. Conviene registrar el impacto sonoro con `despeje ?? vuelo ?? 0` para oír una llegada tras el vuelo y conservar el mismo lector para los cascos.

### Ensayo de escalones

La función opcional `suelo.escalera(e,raiz,pies)` permite ensayar en una copia los módulos de la subida de El Salvador. Se consulta tras prever las dos colocaciones y antes de ajustar las suelas. Cada pie puede recibir una superficie local `recta`, posición `x,z`, orientación `yaw` y elevación `vuelo`. Una superficie `recta` anula la rotación de talón del paso ordinario. La función también puede proponer `e.alturaRecta`. La revisión B30 carece de peldaños activados por defecto. Las medidas del tramo escalonado y las de la ladera continua se mantienen separadas.

## Fuentes de contraste

Las curvas del modelo se diseñaron expresamente para estas figuras. Los valores publicados y las tomas de personas caminando y corriendo sirven para contrastar magnitudes, tiempos y posturas. Los vídeos y el código del juego se generan con las mallas del proyecto.

- C. A. Fukuchi y cols. (2018), [A public dataset of overground and treadmill walking kinematics and kinetics in healthy individuals](https://pmc.ncbi.nlm.nih.gov/articles/PMC5922232/), PeerJ, [10.7717/peerj.4640](https://doi.org/10.7717/peerj.4640), figura 3. Se compararon el paso de carga, la flexión en vuelo y el giro de la pelvis.
- R. K. Fukuchi y cols. (2017), [A public dataset of running biomechanics and the effects of running speed on lower extremity kinematics and kinetics](https://pmc.ncbi.nlm.nih.gov/articles/PMC5426356/), PeerJ, [10.7717/peerj.3298](https://doi.org/10.7717/peerj.3298), figura 3 y tabla 4. Se cotejaron la cadencia y el máximo de flexión. Ambos artículos están bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- [CMU Graphics Lab Motion Capture Database](https://mocap.cs.cmu.edu/), series 07 y 16 para andar y 09 para correr. Se midieron distancias y ángulos de las articulaciones a intervalos equivalentes a 1/60 s. La carpeta de pruebas conserva magnitudes agregadas. Los datos originales y su conversión quedan fuera de la entrega.

> The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

La [carpeta de pruebas](../../../Pruebas/Figuras/Movimiento/LEEME.md) reúne la comparación visual, los recuentos y los límites de la medición.
