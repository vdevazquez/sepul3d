# La llegada a El Salvador

[Dos láminas de control](Control_Subida.pdf) · [Mediciones](medicion_desembarco.json) · [Superficie de juego](Desembarco.json) · [Control de malla](control_desembarco.json) · [Comparación en el motor](prueba_desembarco.json)

**Cambio de pendiente cerca de los 91,12 m de recorrido en planta.** En esta zona los ecos de suelo pasan de una pendiente longitudinal próxima al 69 % a otra del 9 %. El tramo final sigue en ascenso. En el motor se ha ajustado la superficie de paso en el centro de la calle sin cambiar su planta ni los extremos de la guía. Las observaciones no distinguen la posición de cada peldaño, el borde de una meseta ni el encuentro lateral con el pretil.

## Cómo se sitúa

Las coordenadas se expresan en metros. Se suma el origen local (437250, 4572050, 900) para obtener este y norte en ETRS89 / UTM 30N y la cota absoluta. La distancia S se mide en planta desde el Teatro siguiendo la [vía OSM 292662915](https://www.openstreetmap.org/way/292662915). En el último segmento, el desplazamiento E positivo va hacia el suroeste. El punto final está en X −60,07 e Y 39,87, a S 92,830 m y cota 1007,516 m en ambas mallas.

Se han usado 68 retornos de suelo de clase 2 en la ventana S de 88,50 a 93,50 m, a 1,35 m o menos del eje. Los puntos más allá del extremo dan apoyo al cálculo de la pendiente en la parte alta. La guía termina en el mismo sitio. El segmento catastral de X −60,2785 e Y 36,6215 a X −56,868 e Y 42,0015 cruza el eje en S 91,252 m. La parcela contiene los centroides de las partes 0394, 0395 y 0396 de la iglesia. El cruce sirve de referencia planimétrica independiente. Una linde catastral no determina la altura del pavimento.

## Elección de la rasante

Se ajustaron dos planos con pérdida robusta a los ecos próximos al eje. Sus prolongaciones se cortan en S = 91,119738 + 0,07684 × E. En el eje queda 13,25 cm antes de la linde. A cada lado se usa una transición parabólica de hasta 48 cm de longitud en planta. En la ventana de cálculo se compararon un plano único, dos planos con encuentro obligado en la linde, dos planos con encuentro libre y diez longitudes de transición. El código vuelve a calcular también la cuadrícula original de 50 cm con sus 14 vecinos para cada muestra de verificación.

Cada serie omite una banda, vuelve a estimar las superficies sin esos retornos y comprueba la cota donde faltan. Se repite hasta verificar los 68 puntos en cada dirección. Los errores se dan en centímetros. El percentil 95 corresponde al valor absoluto de los residuos.

| Retirada de datos | Error cuadrático medio anterior | Con transición | Percentil 95 anterior | Con transición |
|---|---:|---:|---:|---:|
| Bandas a lo largo del eje de 50 cm | 3,63 | 2,56 | 6,84 | 5,80 |
| Bandas laterales de 45 cm | 3,20 | 2,40 | 6,80 | 5,59 |

La opción de 48 cm obtuvo el menor error cuadrático medio de ambas series. La de 40 cm da cifras cercanas, 2,56 y 2,41 cm. El cruce de las prolongaciones varía entre S 91,103 y 91,151 m al retirar bandas. Las mismas pruebas sirvieron para elegir el ajuste. Los errores describen la consistencia interna del modelo continuo con una campaña y no acreditan precisión absoluta sobre la calle.

## Paso del ajuste a la geometría

Se sustituyen 71 celdas, que ocupan 17,75 m². El perímetro conserva sus 42 aristas. La corrección crece entre S 88,50 y 89,20 m y se desvanece de S 91,75 a 92,50 m. En dirección transversal se aplica íntegra hasta 1,03 m del eje y disminuye hasta cero a 1,57 m. La interpolación triangular conecta estos valores. Los perfiles a nueve distancias de hasta 1,25 m a ambos lados conservan el sentido de subida.

De los 93 vértices originales cambian 50 interiores. Se añaden 192 vértices y el resultado contiene 285 vértices y 526 triángulos. Frente a la cuadrícula, 201 vértices tienen diferencias de cota que van de −2,86 a +5,52 cm. Las [cuatro densidades](variantes_desembarco.json) dieron, respectivamente, 142, 526, 1194 y 2146 triángulos. La segunda, con 25 cm de separación interior, ofreció el menor error cuadrático medio sobre los 68 retornos.

| Comprobación de las mallas con todos los datos | Antes | Después |
|---|---:|---:|
| Error cuadrático medio en los 68 retornos de ajuste | 2,63 cm | 2,08 cm |
| Error absoluto máximo en esos retornos | 8,90 cm | 5,47 cm |
| Error cuadrático medio de los 83 retornos dentro del recorte | 3,29 cm | 2,93 cm |
| Percentil 95 en esos 83 retornos | 6,74 cm | 5,95 cm |

En 49 de los 83 puntos cambia más de un milímetro la altura interpolada. El mayor empeoramiento individual es de 3,82 cm. El perfil móvil y el CSV general del LiDAR siguen siendo la referencia original. Las cifras de la tabla miden el ajuste con todos los datos disponibles, incluidas las observaciones que se utilizaron para estimarlo.

## Prueba en el prototipo web

El [ensayo](prueba_desembarco.mjs) compara en memoria la cuadrícula anterior con la propuesta y repite la marcha directamente con las alturas integradas en el motor. Se usaron once separaciones del eje entre −1,25 y +1,25 m, ambos sentidos y dos peticiones de marcha, normal y carrera. El juego conserva su limitador en la escalera. Se añadieron cuatro recorridos automáticos completos con cámara normal y suave. Los cálculos de este tramo cubren 9536 pasos de simulación a 60 Hz entre S 88,10 y 92,55 m por variante.

* Los 48 recorridos se completaron en ambas variantes sin inversiones de pendiente, contactos detectados ni cámara por debajo del margen de 12 cm. Las 177 500 consultas puntuales de altura coincidieron con la versión integrada y también coincidieron los resultados de marcha.
* El máximo cambio vertical del suelo entre pasos pasó de 5,12 a 5,07 cm. En marcha guiada, el máximo cambio entre dos incrementos verticales consecutivos pasó de 2,32 a 1,69 mm en ascenso y de 2,37 a 1,98 mm en descenso.
* El mayor desplazamiento de cámara entre pasos aumentó de 8,74 a 8,90 cm. Es un incremento de 1,66 mm. Estas medidas corresponden a la simulación del movimiento. El rendimiento gráfico se prueba por separado.

Falta confirmar sobre el terreno la última tabica, las pendientes transversales, las aristas del pretil y los apoyos laterales. El [cuaderno de campo](Campo.html) distingue este ascenso de la escalera previa junto a Trigo 3.

## Reproducción

Se utilizan NumPy, Shapely 2.2, SciPy y Node 24, el mismo recorte de [recortar.py](../Nube/recortar.py) y el [ZIP de parcelas INSPIRE de Sepúlveda](https://www.catastro.hacienda.gob.es/INSPIRE/CadastralParcels/40/40227-SEPULVEDA/A.ES.SDGC.CP.40227.zip) con las sumas del registro. La lámina requiere ReportLab y pdftoppm. Para repetir todo el proceso, trabaja en una copia del proyecto. La opción de guardado reemplaza las salidas locales.

```sh
python medir_desembarco.py nube.npz cp.zip
python desembarco.py nube.npz --comparar --guardar
node prueba_desembarco.mjs --guardar
python lamina_subida.py nube.npz
```

Obra derivada de LiDAR-PNOA-cob3 2022–2025. IGN · CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro, 40227, edición INSPIRE CP y BU de 21/08/2026. Producto derivado sin carácter oficial. Ejes © colaboradores de OpenStreetMap · ODbL 1.0 · www.openstreetmap.org/copyright. Se mantienen los [créditos y las condiciones generales de uso](../../Docs/Fuentes.md).
