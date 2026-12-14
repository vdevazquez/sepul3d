# Elvira, la gente de la fila y los dos sacos

El movimiento de las figuras se calcula en dos momentos. La [locomoción](../Movimiento/Pisadas/LEEME.md) fija la postura y los puntos de contacto al ritmo del motor. Después, [actuacion.js](../../../PrototipoWeb/actuacion.js) orienta las miradas y completa el gesto de los brazos. Las manos que llevan el ramal o cargan un saco conservan el agarre. Al terminar el dibujo se recupera la postura de la simulación.

En [vestuario.js](../../../PrototipoWeb/vestuario.js) la saya sigue la posición de las rodillas, la inclinación de las cañas y la apertura de los pies. La tela que cuelga tarda en reaccionar al paso. Cuando el talón sube, la parte de atrás se recoge sobre la caña. Si se acerca a un plano de pared, la orilla se recoge hacia el cuerpo. El bajo consulta la misma superficie local que la planta de las botas. Un pliegue que encuentra suelo alto levanta en parte los pliegues vecinos. Las medidas del ensayo se refieren a estas mallas. No hay un cálculo de fuerzas de tejido.

## Pruebas en Three.js sin dibujar la calle

| Prueba | Medida | Alcance |
|---|---|---|
| [Prenda](prenda.json) | 11 series y 11.940 posturas | Movimiento de las palmas, pies, bajo de la saya, intersecciones de bota y caña contra el paño y de las mangas contra el manto |
| [Pared](pared.json) | 21 trayectos y 17.949 posturas, de ellas 6.188 junto a muros | Vértices de zapatos, piernas, ropa, manos y mangas, con tolerancia de un cuarto de milímetro en el plano de pared |
| [Carga](carga.json) | 2.852 posturas y 5.022 lecturas de palma sujetando tela | Los dos sacos al tomar y al entregar. Se cotejan agarre, postura, contacto de manos y paso del saco junto al cuerpo |
| [Ritmo](ritmo.json) | 4 traslados muestreados a 60 Hz | Tiempos de agarre, elevación, salida, llegada y depósito, con las pisadas observadas en los modelos |
| [Cuaderno](cuaderno.json) | 552 muestras por perspectiva a 30 Hz | Giro hacia Inés y los vecinos, interrupción, reanudación, cambios rápidos de interlocutor y pausa de lectura |

No hubo cruces detectados en los ensayos de prendas y paredes. El mínimo del bajo fue de 4,52 mm al subir a El Salvador por el perfil continuo, en 4.844 posturas de ascenso. En el descenso de 4.096 posturas fue de 121,77 mm. El muestreo se hace en 32 puntos del borde por postura. Entre dos puntos o dos tiempos se podría pasar por alto una intersección.

En la carga hubo contacto de palma en las 5.022 lecturas. El centro medido entra entre 1,78 y 2,22 mm en el saco para representar la compresión de la tela. No se detectaron cruces con las otras piezas examinadas. El [banco de maniobras](../../Porte/Verificacion.json) controla también la cámara y el entorno de la plaza. En el cuaderno se observaron 99 muestras de lectura estable en cada perspectiva. El diálogo mantiene el tiempo diegético detenido mientras el gesto termina.

Estas pruebas son una autoevaluación técnica. No dan una puntuación sobre la naturalidad del movimiento. El repertorio gestual, el ajuste histórico de las prendas y el comportamiento en encuentros no incluidos siguen en estudio.

## Repetición

Desde esta carpeta con Node 24, las dependencias de PrototipoWeb y las partidas de ensayo restauradas.

```bash
salida="$(mktemp -d)"
SALIDA="$salida/prenda.json" node prenda.mjs
TODAS=1 SALIDA="$salida/pared.json" node pared.mjs
SALIDA="$salida/ritmo.json" node ritmo.mjs
SALIDA="$salida/carga.json" node carga.mjs
SALIDA="$salida/cuaderno.json" node cuaderno.mjs
```

[El método geométrico](malla.mjs) busca aristas que atraviesen los triángulos de la otra pieza en ambas direcciones. Puede omitir un segmento contenido por completo o una superposición coplanaria. Se comprueba que las fuentes de cada ensayo conserven sus huellas hasta terminar.
