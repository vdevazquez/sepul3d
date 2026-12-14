# Del Azogue a la esquina del Museo

[Cuenta y paso por el arco](medidas.csv) · [Llegada a Domingo](domingo.csv) · [Estudio de la cubierta 0571](../../Techos/Fernan12/LEEME.md) · [Control de la rasante de Alfonso VI](../Corral/LEEME.md)

Estas medidas de encuadre documentan la pasada **H05** que motivó las comprobaciones del Museo. Corresponden al montaje de Blender con SHA-256 `e0d3bbd4aecb204ee17c4d7a5ad5d8e8e7644d502832fe6c964ed4c363509219` y al registro óptico `0d543cc709e3558e1971f57047a953dc733dab74c9fe1b37a7c992d607a4315e`. La geometría de 0590 se conserva en H06. Cambian la descripción de la torre en el inventario y la representación de 0571 al fondo de la calle alta. La ocupación en píxeles puede cambiar con una nueva cámara, iluminación o geometría.

## Lectura de los alzados desde el juego

Se reproducen las últimas 3.794 y 940 iteraciones de Pruebas/Mision/Llegada/AN10/Aventura.json desde la plaza al corral y la cuenta. Los 50 pasos finales llevan a Domingo. Se usan World, step y camera a 60 Hz. Las posiciones de la jugadora y el número de pasos coinciden exactamente en cada parada. La mula quedó fuera de cuadro, sin ramal y a más de 100 m. La llegada a la cuenta y la interacción con Domingo ocurren en Santos Justo y Pastor. El cierre de la historia transcurre en otro punto.

Cada 20 iteraciones, más los finales, se estima la primera superficie estática por píxel usando el proyector de Presencia, 480 × 270 y distancia máxima de 48 m. En las paradas se usa 1280 × 720. T es la cámara de marcha, H la sensibilidad a altura ocular 1,65 m y mirada horizontal. Los Giros son escenarios manuales ±45°. No se contabilizan oclusiones por el personaje, animaciones ni interfaz. La asignación al tramo DGC se estima por proximidad. En las piezas singulares se requiere inspección del modelo para distinguir una pared ya descrita de otra sin resolver.

| Vista | 590/5 | 586/0 | 570/4 | 566/4 | 560/4 |
| --- | ---:| ---:| ---:| ---:| ---:|
| Cuenta T063 | 14,73 % | 3,30 % | 2,85 % | 2,80 % | 2,08 % |
| Domingo T066 | fuera de los siete mayores | 5,91 % | 4,62 % | 3,04 % | 1,86 % |

Santos 2 domina la aproximación, media de cuadro 13,38 % y máximo 19,63 %, entre progresiva 169 m y la cuenta. La imagen de control DGC 13/04/2015 respalda dos pares de balcones de ese paño, en fuerte escorzo. La torre 586/41, incorporada al registro de H06, ya tiene contrafuerte, reloj, campana y pareja de vanos en la malla del Museo. El número 1 comprende 559–569. La ficha 388 del PECH de 2016, catálogo pp. 251–252, muestra portada y galería. No identifica huecos de 560/4. La fachada de Fernán González 10 acredita el testero contrario al 582/1 de esta aproximación. El lado visible desde el recorrido sigue pendiente de contraste.

## Límites por elemento

* 590/5. U positiva de la esquina del Museo hacia el Azogue, D exterior hacia la calle. Un ajuste robusto a 16 ecos de fachada en 2018 sugiere D=0,05943+0,04604 U m con mediana de residuo absoluto 0,0235 m y p95 0,2869 m. El extremo resultaría 0,770 m más adelantado. Los máximos de alcance de la cubierta por intervalos de 1 m en 2025 quedan a unos 0,45 m de la línea corregida. Ninguno de los retornos de suelo de ambos vuelos invade el área hipotética de 6,402 m². Acortar así el retorno de 590/4 deja de 0,626 a 1,010 m para el portal actualmente representado con 0,934 m de hoja, más jambas. Se recomienda conservar la geometría actual, medir el quiebro y verificar in situ los bajos antes de decidir.
* 560/4. Cresta y patio o fondo en niveles distintos. En 2025 se hallan 38 retornos bajos hasta cuatro metros al interior con z local mediana 80,334 m. La nube de 2018 deja ese ámbito sin apoyo bajo. Cero ecos de pared de 2025 en la banda de ±23 cm y alturas visibles. Geometría de abertura sin resolver.
* 559/6–8. La franja interior de 1,5–5 m desde la cara 7 tiene z mediana 88,139 m en 2025, 88,22 m en 2018. En 2025, 133 de sus 137 retornos están clasificados como suelo. En 2018, los 46 son de edificio. Se retiene la discrepancia antes de sustituir el volumen de 93,151 m.
* 571. El control sobre la planta interior separa tres pendientes principales. En H06 la [variante B de la cubierta](../../Techos/Fernan12/LEEME.md) añade el ajuste del borde. La fachada del testero es un lote aparte. El resto del volumen pendiente se conserva con acabado neutro.

## Repetir las mediciones

Los archivos CSV de la pasada H05 y sus [posiciones](marcha.json) se mantienen como observaciones históricas. La columna `pct` mide fracción de pantalla en tanto por ciento. Las columnas `ix` e `iy` delimitan la zona de pantalla y `zmin` y `zmax` indican las alturas locales de la arista que recibe las visuales. La [proyección utilizada](../../Presencia/ensayo.py) considera las fachadas, la superficie y el mobiliario disponible en esa versión.

Para contrastar esas observaciones con los dos vuelos, defina las variables de los LAZ según la [guía del tejado](../../Techos/Fernan12/LEEME.md). Desde `Arte/Geometria` ejecute `python3 Portales/Museo/observaciones.py`. El programa calcula [ecos dentro de la banda visible](ecos.json), [niveles de control](alturas.json), [alcance de cubierta](vuelo590.json), [plano probable de fachada](lateral590.json) y [efecto sobre huellas, suelo y marcha](contraste590.json). El contraste se repitió desde los archivos originales y devolvió los mismos resultados que las dos extracciones parciales independientes. La hipótesis de mayor avance de 0590 se mantiene fuera de la maqueta y del cálculo de colisión.

## Fuentes y límites de uso

Dirección General del Catastro, INSPIRE Edificios y Direcciones, Sepúlveda 40227, consulta de 21/08/2026 según el registro de la base. Datos transformados, sin carácter oficial. Consulta exterior y PECH solo como prueba de hechos visibles. Las fotografías o páginas originales de uso restringido permanecen fuera de cualquier entrega. Obra derivada de LiDAR-PNOA-cob2 2017 y LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Observaciones de 2018 y 13/09/2025. Ejes © colaboradores de OpenStreetMap, ODbL 1.0.
