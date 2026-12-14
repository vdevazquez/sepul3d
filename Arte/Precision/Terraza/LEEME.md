# Barbacana 2 · pie de la terraza

**El giro anterior llevaba a los dos vecinos hacia el desnivel de la terraza.** La superficie de 50 cm mezclaba las cotas de los dos lados y elevaba la calle antes del murete. Con el suelo corregido y el paseo por el lado bajo, el máximo del primer vecino dentro del recorte pasa de **51,0 % a 13,6 %**. El acceso desde el sur sigue pendiente de medición.

[Planta, secciones y paso antes y después](Terraza.png) · [Malla compartida](Pie0817.json) · [Mediciones](Control.json) · [Ensayo del motor](Motor.json) · [Encuentros](Encuentros.json)

Análisis del 14 de diciembre de 2026. Vuelo del 13 de septiembre de 2025, 12:59:40 UTC. ETRS89 / UTM 30N, EPSG 25830. Metros locales X = E − 437250, Y = N − 4572050, Z = cota ortométrica − 900. El PK mide la distancia en planta desde el comienzo del recorrido del juego. En X 50,27 e Y 0,33, a 36,2 cm del extremo provisional del murete, PK 70,975, se pasa de Z 78,312 a 78,195 m. Los **11,7 cm** expresan el cambio entre interpolaciones. El eco de suelo más próximo se encuentra a 40 cm en planta.

## Lo que se pudo medir

[Observaciones.csv](Observaciones.csv) retiene 1.362 retornos no retirados de la tesela 437-4573, con tiempo, faja, canal, clase, número de retorno, intensidad y canales de color. [Secciones.csv](Secciones.csv) recoge las dos mallas cada centímetro en los cortes de la lámina. Allí se proyectan los ecos hasta 25 cm a cada lado del plano vertical.

Al sur, cuatro secciones casi coincidentes en Y permiten contrastar las dos bandas de suelo de clase 2. La última muestra una diferencia de 36,2 cm en 80,6 cm de planta. Esa diferencia por sí sola admite un bordillo, escalones u otra transición. Faltan observaciones que distingan entre esas posibilidades.

| Eco oeste X, Y, Z | Eco este X, Y, Z | Desnivel |
|---|---|---:|
| 50,586 · −2,341 · 78,490 | 51,402 · −2,314 · 78,735 | 24,5 cm |
| 50,572 · −1,929 · 78,456 | 51,384 · −1,898 · 78,751 | 29,5 cm |
| 50,557 · −1,509 · 78,433 | 51,368 · −1,482 · 78,733 | 30,0 cm |
| 50,545 · −1,095 · 78,379 | 51,351 · −1,068 · 78,741 | 36,2 cm |

Los **23 ecos de clase 3** del [análisis de la terraza](../../Geometria/Techos/control_terraza.json) proceden de dos barridos de una misma faja, la 7531. Hay 13 y 10 retornos, de los que 20 son únicos y 3 son segundos de dos. Sus alineaciones también son las del sensor. Por ejemplo, la fila oeste salta desde el suelo en Y −1,095 a Z 78,674 en Y −0,600 y Z 78,899 en Y 0,314. La fila este alcanza Z 78,880 en Y 0,008. La clase automática NPC01 los etiqueta como vegetación baja. Los índices espectrales medianos en ambas filas, 0,157 y 0,156, se acercan al 0,131 del suelo vecino. Color y alineación son insuficientes para certificar material, anchura o final de un muro. Conservamos todos los registros separados del suelo.

## Criterio del recorte

- La [pieza](Pie0817.json) sustituye 47 celdas, 11,75 m², entre X 50 y 52 e Y −2,5 y 4. Contiene 82 vértices y 128 caras. De sus 48 vértices interiores, 31 conservan las coordenadas de **todos** los ecos de suelo incluidos. Los otros 17 interpolan el cambio de nivel. Los 34 vértices de junta conservan el borde regular.
- Dos planos robustos independientes describen la rasante baja y alta, con 65 y 51 apoyos. Al retirar una de cinco bandas sucesivas en Y y repetir para las cinco, los errores absolutos del percentil 95 son 4,88 y 5,11 cm. Miden la coherencia interna de esos apoyos. En el recorte, el residuo máximo inicial de 6,82 cm en los propios puntos ajustados queda por debajo de 0,005 mm en el motor por construcción. La precisión absoluta local sigue sin control terrestre.
- La cara exterior sigue el [contorno de ensayo](../../Geometria/mobiliario_terraza.json) desde Y 0,53. Al sur se enlazan los apoyos sin prolongar la colisión del murete. El límite de esa interpolación cruza el eje en Y −2,456. El murete modelado se mantiene a 0,906 m o más del eje. Su posición sigue siendo provisional.
- La versión integrada sustituye tres puntos estimados del borde alto por apoyos reales hasta Y 1,857. La máxima pendiente de la calle al oeste es 19,37 %. En el lado alto, alrededor de X 51,01 e Y 1,75, queda un triángulo con 104,67 % fuera de las huellas ampliadas 25,7 cm. Es un enlace interpolado que exige comprobación sobre el terreno. Las caras más empinadas quedan bajo el modelo. El análisis de acceso supone los contornos activos en el laboratorio.
- Las alturas relativas de los dos últimos contornos de colisión pasan a 1,94625 y 0,90730 m para conservar sus techos a Z 79,817 y 78,952 m. Se mantienen los polígonos, la arquitectura, los ejes y los apoyos originales de la nube.

## Prueba de marcha

Física del motor web con paso de 1/60 s, sin imagen. Pendiente absoluta entre posiciones consecutivas dividida por el desplazamiento horizontal, con mínimo de 0,5 mm en el denominador. Se ha conservado la [traza del primer peatón](Traza_anterior.csv) y el [registro previo](Antecedente.json) para distinguir la geometría del cambio de dirección. La lámina y esta tabla toman solo los pasos cuyo extremo está dentro del recorte, con Elvira quieta en PK 78.

| Trayectoria del primer peatón | Malla anterior | Suelo actualizado |
|---|---:|---:|
| Anterior, cruzando el enlace | 50,96 % | 45,61 % |
| Actual, en el lado bajo | 38,33 % | 13,59 % |

En el pico original la velocidad efectiva fue 1,245 m/s. Las diez rectas de control independientes se hicieron a 1,42 m/s en ambos sentidos y alcanzaron un máximo del 13,59 % en el suelo actualizado. En [Paso.csv](Paso.csv), `antes` y `ensayo` designan superficies y `traza` y `peaton0` distinguen el paseo anterior del actual.

El ensayo con `World.step` incluye tres esperas de 225 s en PK 51, 78 y 94 y dos recorridos con y sin coches. Las dos rutas finalizan en 6.447 pasos cada una. En el recorte, Elvira llega al 18,76 % y la mula al 16,21 %. Ocho recorridos adicionales sobre el eje entre PK 66 y 76 pasan en las dos direcciones, a 1,42 y 4,2 m/s, con el laboratorio activo e inactivo.

[Encuentros.json](Encuentros.json) mide la cesión de paso de ambos vecinos. Elvira ocupa 111 posiciones, cada 25 cm entre PK 66 y 75, en el centro y a 50 cm a ambos lados. Se simulan 34 s por posición a partir del segundo 40. Las 135.639 observaciones locales dan cero solapes con Elvira o los contornos. El máximo del 19,28 % aparece en X 50,071 e Y −1,477. Hubo ocho pasos bajo 0,04 m/s y la racha más larga fue de cinco pasos, 83 ms. Estas pruebas no miden rendimiento gráfico ni validan la ejecución en Unreal.

## Reproducción

Desde esta carpeta, en una copia completa del árbol de trabajo. Se probaron Python 3.12.14, NumPy 2.3.5, SciPy 1.17, Shapely 2.2, Matplotlib 3.10 y Node 24. Los registros identifican mediante SHA-256 la versión ensayada del motor. El antecedente es una medición histórica. El validador reproduce su trayectoria sobre ambas superficies con el motor disponible.

```bash
python -B verificar.py
python -B terreno.py
node validar.mjs --guardar
node encuentros.mjs --guardar
python -B lamina.py
python -B verificar.py
```

Para repetir también la extracción se necesita laspy con lazrs. Obtener la tesela con el [procedimiento de la carpeta superior](../LEEME.md), cotejar su [ficha de origen](../Teselas_2025.json) y ejecutar `python -B recortar.py ruta_a_originales` antes de regenerar los resultados.

Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. IGN y © Junta de Castilla y León · ITACyL. Cartografía disponible gratuitamente en www.jcyl.es. Adaptada por recorte, traslado, ajuste y triangulación. Huellas derivadas de la Dirección General del Catastro, INSPIRE Buildings 40227, sin carácter oficial. Ejes © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. [Condiciones de la copia regional y atribuciones](../LEEME.md#créditos-y-condiciones).
