# Pisadas en el Trigo y El Salvador

Esta revisión prueba la combinación de las teclas con el movimiento de Elvira, incluida la recuperación del apoyo al salir de una esquina. Las mallas son las del navegador. La física sigue siendo cinemática, con curvas de zancada, objetivos de tobillo y rodilla y restricciones del terreno. La posición de los pies proviene de la superficie visual local y los movimientos del cuerpo. La tela se adapta en el momento de dibujar. La cuerda se resuelve antes de colocar la ropa de viaje.

## Control con la misma trayectoria

[Resultados](Resultados.json) compara la marcha inicial de H05 y la nueva figura sobre las mismas 288 entradas. Las dos usan aquí el mando nuevo. Son las siete familias de la [primera comparación](../LEEME.md) y la secuencia de 825 posturas del [Trigo](../../../Movimiento/Trigo.json). En cada figura se estudian 119.265 posturas, muestreadas a 60 Hz. Las cifras de esta tabla cuentan casos, no personas.

| Criterio de detección | Marcha inicial | Pisadas |
|---|---:|---:|
| Se invierte el orden lateral de las botas | 448 de 119.265 | 0 de 119.265 |
| Una bota penetra en la otra más de 0,5 mm | 113 de 119.265 | 0 de 119.265 |
| Un vértice de bota está más de 1 mm bajo el suelo | 0 de 238.530 | 0 de 238.530 |
| Ambos pies en el aire por más de 1 mm a menos de 1,70 m/s | 56 de 92.529 | 0 de 92.529 |
| Avanzan mano y pie del mismo lado, con más de 38 cm entre botas y sin ramal | 44.082 de 44.718 | 0 de 47.008 |
| El centro de la palma rebasa un muro más de 0,5 mm | 1.653 de 11.490 | 0 de 11.490 |
| Un vértice de bota rebasa un muro más de 0,5 mm | 360 de 37.548 | 0 de 37.548 |

La comprobación entre botas usa secciones convexas. Los recuentos de palma usan el centro de agarre. Ambos métodos pueden omitir una intersección parcial. La [prueba del vestuario](../../Actuacion/LEEME.md) añade vértices de las manos y otras partes de la figura.

## Del talón a la puntera

Al girar, se retiene el pivote que toca el suelo y se permite que el resto de la bota rote alrededor de él. Si el giro va a cerrar el hueco de paso, se adelanta el relevo de la otra bota. El talón deja la vertical de apoyo al final de la impulsión y la punta se levanta al entrar el talón.

En la [prueba de rasante](Rasante.json), 138.452 parejas consecutivas de una misma bota dieron una distancia mínima de hasta 1 mm al suelo en ambas posturas. Se cotejan los vértices de la suela y cuatro puntos interiores. El máximo avance del punto de apoyo en ese conjunto fue de 1,145 mm, al iniciar un vuelo en el paso 263 del giro C135_7. Las 895 parejas en el Trigo dieron 0 mm con el redondeo del registro. La medida vale para esos instantes discretos. No comprueba fuerzas de reacción ni adherencia física entre dos fotogramas.

En 6.188 de los 17.949 cuadros de calle, el banco de [contactos](Contactos.json) encontró una arista de pared próxima. Ninguno de los 2.945.488 vértices muestreados de bota o caña rebasó su cara más de 0,25 mm. Los 492 cambios de ramal sin avance de reloj dejaron inmóviles los apoyos. El [banco de la mula](Ramal.json) mide la mano, los extremos visibles del ramal, la anilla y los apoyos.

## Comparación con personas

El [análisis de la marcha](Cinematica.json) mide 350 posturas útiles por tramo recto. Las [tomas humanas de CMU](../Referencias.json) se comparan por velocidades. Las de 1,65 m/s son 16_21 y 16_22. Para 3,50 m/s se consideran 09_01, 09_03, 09_07 y 09_11.

| Magnitud | Marcha anterior del prototipo, B30 | Pisadas | Referencia humana |
|---|---:|---:|---:|
| Recorrido lateral de cabeza al andar | 46,65 mm | 47,78 mm | 42,56 a 53,91 mm |
| Recorrido lateral de pelvis al andar | 57,79 mm | 57,09 mm | 56,78 a 71,85 mm |
| Correlación de la apertura longitudinal de muñecas y tobillos al andar | −0,998 | −0,998 | −0,981 a −0,965 |
| La misma correlación al correr | −0,922 | −0,922 | −0,879 a −0,799 |
| Cambio de la flexión de rodilla entre dos intervalos, p95 al andar | 3,64° | 2,50° | 1,57° a 1,73° |
| La misma medida en carrera | 7,33° | 4,27° | 3,60° a 4,59° |

La cadencia de Elvira se estima en 138,46 pasos/min a 1,65 m/s, 172,53 a 3,50 m/s y 179,44 a 4,20 m/s. La rodilla todavía cambia de velocidad con brusquedad al caminar y el braceo en línea recta sigue muy ligado al instante del paso. En la [prueba de torsión](Torsion.json), las 937 observaciones de bota en contacto del Trigo dieron 29,14° en el percentil 95 y 50,53° de máximo respecto a la pelvis. La serie de cambios repetidos llegó a 81,75°, sobre la punta. Es la orientación relativa de la bota, no el giro interno de la articulación. Los [marcadores humanos](../Torsion_CMU.json) se clasificaron por altura y velocidad. La detección de contacto es distinta en las dos fuentes.

## Coste aislado

[Muestra normal](RendimientoNormal.json) de 9.264 animaciones de Elvira sobre AMD EPYC 9V74, sin dibujar, vestir a la figura o resolver la cámara. Mediana 0,0524 ms, p95 0,1529 ms, p99 0,6047 ms, máximo 73,90 ms y 11 llamadas de más de 16,67 ms, el 0,119 %. Se compartió la CPU con grabaciones y comprobaciones. Se conserva la [segunda medida con Node en un hilo](Rendimiento.json). El coste de la animación aislada no predice la frecuencia de dibujo del juego.

## Repetición

Desde Pruebas/Figuras/Movimiento. Usar Node 24, Python 3 con NumPy y las dependencias de PrototipoWeb. Las firmas de los modelos y del controlador deben corresponder a la revisión ensayada.

```bash
salida="$(mktemp -d)"
export TRIGO=1
SALIDA="$salida/Resultados.json" node ensayo.mjs
SALIDA="$salida/Contactos.json" node contactos.mjs
SALIDA="$salida/Rasante.json" node rasante.mjs
SALIDA="$salida/Ramal.json" node ramal.mjs
SALIDA="$salida/Torsion.json" node torsion.mjs
node cinematica.mjs | python3 referencias.py --modelos > "$salida/Cinematica.json"
SALIDA="$salida/RendimientoNormal.json" node rendimiento.mjs
SALIDA="$salida/Rendimiento.json" node --single-threaded rendimiento.mjs
```

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
